from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Profile, Patient, Department, Doctor, Slot, Appointment
import re
from datetime import date
from django.db import transaction


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    phone = serializers.CharField(max_length=15)
    date_of_birth = serializers.DateField(required=False, allow_null=True)
    gender = serializers.ChoiceField(
        choices=['male', 'female', 'other'], required=False, allow_blank=True
    )
    blood_group = serializers.ChoiceField(
        choices=['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'],
        required=False,
        allow_blank=True,
    )
    address = serializers.CharField(max_length=250, required=False, allow_blank=True)

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already taken.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered.")
        return value

    def validate_phone(self, value):
        if not re.fullmatch(r'[6-9]\d{9}', value):
            raise serializers.ValidationError("Enter a valid 10-digit mobile number.")
        return value

    def validate_date_of_birth(self, value):
        if value and value > date.today():
            raise serializers.ValidationError("Date of birth cannot be in the future.")
        return value

    def create(self, validated_data):
        phone = validated_data.pop('phone')
        dob = validated_data.pop('date_of_birth', None)
        gender = validated_data.pop('gender', '')
        blood_group = validated_data.pop('blood_group', '')
        address = validated_data.pop('address', '')

        user = User.objects.create_user(**validated_data)
        Profile.objects.create(user=user, role='patient', phone=phone)

        age = None
        if dob:
            today = date.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

        Patient.objects.create(
            user=user,
            age=age,
            gender=gender,
            date_of_birth=dob,
            blood_group=blood_group,
            address=address,
        )
        return user
class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = [
            'id',
            'age',
            'gender',
            'date_of_birth',
            'blood_group',
            'address'
        ]
class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['id', 'name']


class DoctorSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = Doctor
        fields = ['id', 'name', 'department', 'department_name', 'fees', 'experience']

    def get_name(self, obj):
        full = obj.user.get_full_name()
        return f"Dr. {full or obj.user.username}"
class DoctorCreateSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=6)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    department = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all()
    )
    fees = serializers.DecimalField(max_digits=8, decimal_places=2)
    experience = serializers.IntegerField(min_value=0)
    @transaction.atomic
    def create(self, validated_data):
        user = User.objects.create_user(
        username=validated_data['username'],
        password=validated_data['password'],
        first_name=validated_data['first_name'],
        last_name=validated_data['last_name'],
        email=validated_data['email']
    )
        Profile.objects.create(
        user=user,
        role='doctor'
    )
        doctor = Doctor.objects.create(
        user=user,
        department=validated_data['department'],
        fees=validated_data['fees'],
        experience=validated_data['experience']
    )
        return doctor

class DoctorUpdateSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    department = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all()
    )
    fees = serializers.DecimalField(max_digits=8, decimal_places=2)
    experience = serializers.IntegerField(min_value=0)
    
class SlotSerializer(serializers.ModelSerializer):
    class Meta:
        model = Slot
        fields = [
            'id',
            'slot_number',
            'date',
            'start_time',
            'end_time'
        ]

class SlotCreateSerializer(serializers.ModelSerializer):
    slot_number = serializers.IntegerField(read_only=True)

    class Meta:
        model = Slot
        fields = [
            'id',
            'doctor',
            'slot_number',
            'date',
            'start_time',
            'end_time'
        ]
        validators = []

    def validate(self, data):
        if data['end_time'] <= data['start_time']:
            raise serializers.ValidationError(
                "End time must be later than start time."
            )

        if data['date'] < date.today():
            raise serializers.ValidationError(
                "Cannot create slots for past dates."
            )

        if Slot.objects.filter(
            doctor=data['doctor'],
            date=data['date'],
            start_time=data['start_time']
        ).exists():
            raise serializers.ValidationError(
                "A slot already exists for this doctor, date and start time."
            )

        return data

    @transaction.atomic
    def create(self, validated_data):
        doctor = validated_data['doctor']

        Doctor.objects.select_for_update().get(
            pk=doctor.pk
        )

        last_slot = Slot.objects.filter(
            doctor=doctor
        ).order_by('-slot_number').first()

        if last_slot:
            validated_data['slot_number'] = last_slot.slot_number + 1
        else:
            validated_data['slot_number'] = 1

        return Slot.objects.create(**validated_data)
class SlotUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Slot
        fields = ['date', 'start_time', 'end_time']
        validators = []

    def validate(self, data):
        start_time = data.get(
            'start_time',
            self.instance.start_time
        )
        end_time = data.get(
            'end_time',
            self.instance.end_time
        )
        slot_date = data.get(
            'date',
            self.instance.date
        )

        if end_time <= start_time:
            raise serializers.ValidationError(
                "End time must be later than start time."
            )

        if slot_date < date.today():
            raise serializers.ValidationError(
                "Cannot update slots to a past date."
            )

        return data

class AppointmentSerializer(serializers.ModelSerializer):
    doctor = serializers.PrimaryKeyRelatedField(read_only=True)
    slot = serializers.PrimaryKeyRelatedField(
        queryset=Slot.objects.all()
    )
    status = serializers.CharField(read_only=True)

    class Meta:
        model = Appointment
        fields = [
            'id',
            'doctor',
            'slot',
            'status',
            'reason',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def create(self, validated_data):
        slot = validated_data['slot']

        return Appointment.objects.create(
            doctor=slot.doctor,
            **validated_data
        )


class DoctorAppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(
        source='patient.user.get_full_name',
        read_only=True
    )
    patient_details = PatientSerializer(
        source='patient',
        read_only=True
    )

    class Meta:
        model = Appointment
        fields = [
            'id',
            'patient_name',
            'patient_details',
            'doctor',
            'slot',
            'status',
            'reason',
            'created_at'
        ]
