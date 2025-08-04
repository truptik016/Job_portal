from django.urls import path
from . import views # Import your views module

app_name = 'jobs' # Define app_name for namespacing URLs (good practice)

urlpatterns = [
    # --- Existing Job-related URLs ---
    path('', views.job_list, name='job_list'),
    path('detail/<int:job_id>/', views.job_detail_view, name='job_detail'),
    path('category/<str:category_name>/', views.category_jobs, name='category_jobs'),
    path('search/', views.job_search_result, name='job_search'), # Corrected name from 'job_serach'
    path('search2/', views.job_search_result2, name='job_search2'), # Keeping this as you had it

    # --- Authentication URLs ---
    path('register/', views.register_view, name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),

    # --- NEW Payment and Subscription URLs ---
    path('job-seeker-packs/', views.job_seeker_packs, name='job_seeker_packs'), # To display the packs
    path('initiate-payment/', views.initiate_payment, name='initiate_payment'), # To start Razorpay payment
    path('payment-success-callback/', views.payment_success_callback, name='payment_success_callback'), # Razorpay redirect after success
    path('payment-failed/', views.payment_failed, name='payment_failed'), # For showing payment failed message
    path('razorpay-webhook/', views.razorpay_webhook, name='razorpay_webhook'), # CRUCIAL: Razorpay's server-to-server notification
    path('dashboard/', views.user_dashboard, name='dashboard'), # User's subscription dashboard
    path('dashboard/edit-profile/', views.edit_profile, name='edit_profile'),
    path('dashboard/upload-resume/', views.upload_resume, name='upload_resume'),
     path('job/<int:job_id>/apply/', views.apply_to_job, name='apply_to_job'),


     # ----Company urls----#

    path('companies/', views.company_list, name='company_list'),
    path('companies/<int:pk>/', views.company_detail, name='company_detail'),

]

