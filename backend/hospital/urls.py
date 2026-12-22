from django.urls import path
from .views import AppointmentDetailView, CsrfView, DepartmentDetailView, DoctorCreateView, DoctorDeleteView, DoctorSlotView, DoctorUpdateView, RegisterView, LoginView, LogoutView, MeView,DepartmentListView,DoctorListView,DoctorDetailView,AvailableSlotView, AppointmentListCreateView,PatientDetailView, SlotCreateView, SlotUpdateView,AppointmentCancelView,DoctorAppointmentListView

urlpatterns = [
    path('csrf/', CsrfView.as_view()),
    path('register/', RegisterView.as_view()),
    path('login/', LoginView.as_view()),
    path('logout/', LogoutView.as_view()),
    path('me/', MeView.as_view()),
     path('departments/', DepartmentListView.as_view()),
    path('doctors/', DoctorListView.as_view()),
    path('doctors/<int:pk>/', DoctorDetailView.as_view()),
    path('patient/', PatientDetailView.as_view()),
    path('departments/<int:pk>/', DepartmentDetailView.as_view()),
    path('doctors/create/', DoctorCreateView.as_view()),
    path('doctors/<int:pk>/update/', DoctorUpdateView.as_view()),
    path('doctors/<int:pk>/delete/', DoctorDeleteView.as_view()),
    path('slots/', AvailableSlotView.as_view()),
    path('slots/create/', SlotCreateView.as_view()),
    path('slots/<int:pk>/update/', SlotUpdateView.as_view()),
    path('doctors/<int:doctor_id>/slots/',DoctorSlotView.as_view(),name='doctor-slots'),
    path('appointments/', AppointmentListCreateView.as_view(), name='appointment-list-create'),
    path('appointments/<int:appointment_id>/cancel/',AppointmentCancelView.as_view(),name='appointment-cancel'),
    path('appointments/<int:appointment_id>/',AppointmentDetailView.as_view(),name='appointment-detail'),
    path('doctor/appointments/',DoctorAppointmentListView.as_view(),name='doctor-appointments')
    ]
