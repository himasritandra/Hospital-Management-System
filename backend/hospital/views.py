from django.contrib.auth import authenticate, login, logout
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from rest_framework.generics import ListAPIView,ListCreateAPIView, RetrieveAPIView, RetrieveDestroyAPIView
from .models import Department,Doctor,Slot, Appointment, Patient
from .serializers import (
    DepartmentSerializer,
    DoctorSerializer,
    DoctorCreateSerializer,
    RegisterSerializer,
    SlotSerializer, 
    SlotCreateSerializer,
    SlotUpdateSerializer,
    AppointmentSerializer,
    PatientSerializer,
    DoctorUpdateSerializer,
    DoctorAppointmentSerializer,
)
from django.utils import timezone
from django.db import transaction


def user_data(user):
    if hasattr(user, 'profile'):
        role = user.profile.role
    elif user.is_superuser:
        role = 'admin'
    else:
        role = 'patient'
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'role': role,
    }


@method_decorator(ensure_csrf_cookie, name='dispatch')
class CsrfView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({'detail': 'CSRF cookie set'})


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return Response(
            {
                'message': 'Account created successfully!',
                'user': user_data(user)
            },
            status=status.HTTP_201_CREATED
        )


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is None:
            return Response(
                {'error': 'Invalid username or password'},
                status=status.HTTP_400_BAD_REQUEST
            )

        login(request, user)

        return Response(user_data(user), status=status.HTTP_200_OK)


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({'detail': 'Logged out'})


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(user_data(request.user))
class DepartmentListView(ListCreateAPIView):
    queryset = Department.objects.all().order_by('name')
    serializer_class = DepartmentSerializer
    permission_classes = [permissions.IsAuthenticated]


class DoctorListView(ListAPIView):
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Doctor.objects.select_related('user', 'department')
        search = self.request.query_params.get('search')
        department = self.request.query_params.get('department')
        if search:
            qs = qs.filter(
                Q(user__first_name__icontains=search)
                | Q(user__last_name__icontains=search)
                | Q(user__username__icontains=search)
            )
        if department:
            qs = qs.filter(department_id=department)
        return qs.order_by('user__first_name')


class DoctorDetailView(RetrieveAPIView):
    queryset = Doctor.objects.select_related('user', 'department')
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated]

class DoctorCreateView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        serializer = DoctorCreateSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        doctor = serializer.save()

        return Response(
            DoctorSerializer(doctor).data,
            status=status.HTTP_201_CREATED
        )

class DoctorUpdateView(APIView):
    permission_classes = [permissions.IsAdminUser]
    def put(self, request, pk):
        try:
            doctor = Doctor.objects.select_related('user').get(pk=pk)
        except Doctor.DoesNotExist:
            return Response(
            {'error': 'Doctor not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
        serializer = DoctorUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.update_doctor(doctor, serializer.validated_data)
        return Response(
        DoctorSerializer(doctor).data,
        status=status.HTTP_200_OK
    )
    def patch(self, request, pk):
        try:
            doctor = Doctor.objects.select_related('user').get(pk=pk)
        except Doctor.DoesNotExist:
            return Response(
                {'error': 'Doctor not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = DoctorUpdateSerializer(
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)

        self.update_doctor(doctor, serializer.validated_data)

        return Response(
            DoctorSerializer(doctor).data,
            status=status.HTTP_200_OK
        )


    def update_doctor(self, doctor, data):
        user = doctor.user

        if 'first_name' in data:
            user.first_name = data['first_name']

        if 'last_name' in data:
            user.last_name = data['last_name']

        if 'email' in data:
            user.email = data['email']

        user.save()

        if 'department' in data:
            doctor.department = data['department']

        if 'fees' in data:
            doctor.fees = data['fees']

        if 'experience' in data:
            doctor.experience = data['experience']

        doctor.save()
class DoctorDeleteView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request, pk):
        try:
            doctor = Doctor.objects.select_related(
                'user', 'department'
            ).get(pk=pk)
        except Doctor.DoesNotExist:
            return Response(
                {'error': 'Doctor not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = DoctorSerializer(doctor)
        return Response(serializer.data)

    def delete(self, request, pk):
        try:
            doctor = Doctor.objects.get(pk=pk)
        except Doctor.DoesNotExist:
            return Response(
                {'error': 'Doctor not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        doctor.user.delete()

        return Response(
            {'message': 'Doctor deleted successfully.'},
            status=status.HTTP_200_OK
        )

class AvailableSlotView(ListAPIView):
    serializer_class = SlotSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        doctor_id = self.request.query_params.get('doctor')

        qs = Slot.objects.filter(
            is_booked=False,
            date__gte=timezone.localdate()
        )

        if doctor_id:
            qs = qs.filter(doctor_id=doctor_id)

        return qs.order_by('date', 'start_time')
class DoctorSlotView(ListAPIView):
    serializer_class = SlotSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        doctor_id = self.kwargs['doctor_id']

        return Slot.objects.filter(
            doctor_id=doctor_id,
            is_booked=False,
            date__gte=timezone.localdate()
        ).order_by('date', 'start_time')

class SlotCreateView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        serializer = SlotCreateSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        slot = serializer.save()

        return Response(
            SlotSerializer(slot).data,
            status=status.HTTP_201_CREATED
        )


class SlotUpdateView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def patch(self, request, pk):
        try:
            slot = Slot.objects.get(pk=pk)
        except Slot.DoesNotExist:
            return Response(
                {'error': 'Slot not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if slot.is_booked:
            return Response(
                {'error': 'Cannot update a booked slot.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = SlotUpdateSerializer(
            slot,
            data=request.data,
            partial=True
        )

        serializer.is_valid(raise_exception=True)
        updated_slot = serializer.save()

        return Response(
            SlotSerializer(updated_slot).data,
            status=status.HTTP_200_OK
        )


class AppointmentListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        try:
            patient = request.user.patient
        except Patient.DoesNotExist:
            return Response(
                {'error': 'Patient profile not found.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        appointments = Appointment.objects.filter(
            patient=patient
        ).select_related(
            'doctor__user',
            'doctor__department',
            'slot'
        ).order_by('-created_at')

        serializer = AppointmentSerializer(
            appointments, many=True
        )

        return Response(serializer.data)

    @transaction.atomic
    def post(self, request):
        try:
            patient = request.user.patient
        except Patient.DoesNotExist:
            return Response(
                {'error': 'Patient profile not found.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = AppointmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        slot_id = serializer.validated_data['slot'].id

        try:
            slot = Slot.objects.select_for_update().get(
                id=slot_id
            )
        except Slot.DoesNotExist:
            return Response(
                {'error': 'Selected slot does not exist.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if slot.is_booked:
            return Response(
                {'error': 'This slot is already booked.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if slot.date < timezone.localdate():
            return Response(
                {'error': 'Cannot book a past date.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        appointment = serializer.save(patient=patient)

        slot.is_booked = True
        slot.save(update_fields=['is_booked'])

        return Response(
            AppointmentSerializer(appointment).data,
            status=status.HTTP_201_CREATED
        )


class AppointmentDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, appointment_id):
        try:
            patient = request.user.patient
        except Patient.DoesNotExist:
            return Response(
                {'error': 'Patient profile not found.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            appointment = Appointment.objects.select_related(
                'doctor__user',
                'doctor__department',
                'slot'
            ).get(
                id=appointment_id,
                patient=patient
            )
        except Appointment.DoesNotExist:
            return Response(
                {'error': 'Appointment not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = AppointmentSerializer(appointment)
        return Response(serializer.data, status=status.HTTP_200_OK)


class DoctorAppointmentListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        try:
            doctor = request.user.doctor
        except Doctor.DoesNotExist:
            return Response(
                {'error': 'Doctor profile not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        appointments = Appointment.objects.filter(
            doctor=doctor
        ).select_related(
            'patient__user',
            'doctor',
            'slot'
        ).order_by('-created_at')

        serializer = DoctorAppointmentSerializer(
            appointments,
            many=True
        )

        return Response(serializer.data, status=status.HTTP_200_OK)


class AppointmentCancelView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def patch(self, request, appointment_id):
        try:
            patient = request.user.patient
        except Patient.DoesNotExist:
            return Response(
                {'error': 'Patient profile not found.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            appointment = Appointment.objects.select_for_update().get(
                id=appointment_id,
                patient=patient
            )
        except Appointment.DoesNotExist:
            return Response(
                {'error': 'Appointment not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if appointment.status != 'pending':
            return Response(
                {'error': 'Only pending appointments can be cancelled.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        appointment.status = 'cancelled'
        appointment.save(update_fields=['status'])

        slot = Slot.objects.select_for_update().get(id=appointment.slot_id)
        slot.is_booked = False
        slot.save(update_fields=['is_booked'])

        return Response(
            AppointmentSerializer(appointment).data,
            status=status.HTTP_200_OK
        )
    
class PatientDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        try:
            patient = request.user.patient
        except Patient.DoesNotExist:
            return Response(
                {'error': 'Patient profile not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = PatientSerializer(patient)
        return Response(serializer.data)
    def patch(self, request):
        try:
            patient = request.user.patient
        except Patient.DoesNotExist:
            return Response(
                {'error': 'Patient profile not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = PatientSerializer(
            patient,
            data=request.data,
            partial=True
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)
class DepartmentDetailView(RetrieveDestroyAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [permissions.IsAuthenticated]