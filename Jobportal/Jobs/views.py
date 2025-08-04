
from django.shortcuts import render, get_object_or_404

from django.utils import timezone
from django.contrib.auth.decorators import login_required # <--- ADD THIS LINE BACK
from django.db.models import Q
from django.http import HttpResponse, JsonResponse, HttpResponseForbidden
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import logging
from .models import JobApplication,Company


from .forms import ProfileUpdateForm, ResumeUploadForm
# Authentication imports
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.db import transaction
from django.contrib.auth.views import LoginView as DjangoLoginView
from django.utils.decorators import method_decorator

import json
import razorpay

# Import your models (including SeekerProfile from this same app)
from .models import Job, SeekerProfile, Recommendation, ServicePack, UserSubscription

logger = logging.getLogger(__name__)

# Initialize Razorpay client with your keys from settings.py
# IMPORTANT: Ensure RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET are in your settings.py
razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


from django.utils import timezone
from .models import Job

def home(request):
    featured_jobs = Job.objects.all().order_by('-posted_at')[:6]
    context = {
        'featured_jobs': featured_jobs,
        'now': timezone.now(),
    }
    return render(request, 'index.html', context)

# --- Existing Job-related Views (keep them as they are) ---
def job_list(request):
    jobs = Job.objects.all()
    context = {
        'jobs': jobs,
        'now': timezone.now(),
    }
    return render(request, 'jobs/job_list.html', context)

@login_required(login_url='jobs:login')
def job_detail_view(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    time_difference = timezone.now() - job.posted_at
    days_ago = time_difference.days

    if days_ago == 0:
        posted_ago_display = "Today"
    elif days_ago == 1:
        posted_ago_display = "1 day ago"
    else:
        posted_ago_display = f"{days_ago} days ago"

    apply_deadline_display = (
        job.apply_deadline.strftime("%d %B %Y") if job.apply_deadline else "Deadline not specified"
    )

    return render(request, 'jobs/job_detail.html', {
        'job': job,
        'posted_ago_display': posted_ago_display,
        'apply_deadline_display': apply_deadline_display,
    })

def category_jobs(request, category_name):
    category_display = category_name.replace('-', ' ')
    jobs = Job.objects.filter(category=category_display)
    return render(request, 'jobs/job_list.html', {
        'jobs': jobs,
        'category_name': category_display,
        'now': timezone.now(),
    })

   

# View to list all companies
def company_list(request):
    companies = Company.objects.all()
    return render(request, 'jobs/company_list.html', {'companies': companies})

# View to show details of a specific company
# def company_detail(request, pk):
#     company = get_object_or_404(Company, pk=pk)
#     return render(request, 'jobs/company_detail.html', {'company': company})
def company_detail(request, pk):
    company = get_object_or_404(Company, pk=pk)
    jobs = Job.objects.filter(company=company)

    return render(request, 'jobs/company_detail.html', {
        'company': company,
        'jobs': jobs,
    })


    # Check if user has applied to this job
    has_applied = False
    if request.user.is_authenticated:
        has_applied = job.applicants.filter(id=request.user.id).exists()

    context = {
        'job': job,
        'posted_ago_display': posted_ago_display,
        'apply_deadline_display': apply_deadline_display,
        'has_applied': has_applied,
    }
    return render(request, 'jobs/job_details.html', context)

def job_search_result(request):
    search = request.GET.get('job')
    jobs = Job.objects.filter(
        Q(title__icontains=search) |
        Q(locations__icontains=search) |
        Q(company__name__icontains=search)
    )
    context = {
        'jobs': jobs,
        'now': timezone.now(),
    }
    return render(request, 'jobs/job_list.html', context)

def job_search_result2(request):
    search_query = request.GET.get('job', '').strip()

    if search_query:
        jobs = Job.objects.filter(
            Q(title__icontains=search_query) |
            Q(company__icontains=search_query) |
            Q(locations__icontains=search_query)
        )
    else:
        jobs = Job.objects.none()  # Return empty QuerySet if no search

    context = {
        'jobs': jobs,
        'search_term': search_query,
        'now': timezone.now(),
    }
    return render(request, 'jobs/job_list.html', context)

# --- Custom Registration View ---
def register_view(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        mobile = request.POST.get('mobile')
        experience_type = request.POST.get('experience_type')
        current_city = request.POST.get('current_city')
        total_experience = request.POST.get('total_experience')
        current_salary = request.POST.get('current_salary')
        resume = request.FILES.get('resume')

        if not (full_name and email and password and mobile):
            messages.error(request, "Please fill in all required fields.")
            return render(request, 'jobs/register.html') # Template path updated

        if User.objects.filter(username=email).exists() or User.objects.filter(email=email).exists():
            messages.error(request, "User with this Email ID already exists.")
            return render(request, 'jobs/register.html') # Template path updated

        try:
            with transaction.atomic():
                user = User.objects.create_user(username=email, email=email, password=password)
                user.first_name = full_name.split(' ')[0] if full_name else ''
                user.last_name = ' '.join(full_name.split(' ')[1:]) if full_name and len(full_name.split(' ')) > 1 else ''
                user.save()

                seeker_profile = SeekerProfile(user=user, mobile_number=mobile, full_name=full_name)
                

                if experience_type == 'fresher':
                    seeker_profile.is_fresher = True
                else:
                    seeker_profile.is_fresher = False
                    seeker_profile.current_city = current_city
                    try:
                        seeker_profile.total_experience_years = float(total_experience) if total_experience else None
                        seeker_profile.current_salary_lpa = float(current_salary) if current_salary else None
                    except (ValueError, TypeError):
                        messages.error(request, "Invalid experience or salary format. Please enter numbers.")
                        raise

                if resume:
                    seeker_profile.resume = resume
                seeker_profile.save()

                messages.success(request, "Registration successful! Please log in.")
                return redirect('jobs:login') # Redirect URL updated

        except Exception as e:
            messages.error(request, f"An error occurred during registration. Please try again. ({e})")
    return render(request, 'jobs/register.html') # Template path updated


class LoginView(DjangoLoginView):
    template_name = 'jobs/login.html' # Template path updated
    authentication_form = AuthenticationForm

    def form_valid(self, form):
        messages.success(self.request, "You have successfully logged in.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Invalid username or password.")
        return super().form_invalid(form)


def logout_view(request):
    auth_logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('jobs:login') # Redirect URL updated


# --- NEW Views for Service Packs and Subscriptions ---

def job_seeker_packs(request):
    basic_pack = ServicePack.objects.filter(name='BASIC').first()
    premium_pack = ServicePack.objects.filter(name='PREMIUM').first()
    return render(request, 'jobs/job_seeker_packs.html', { # Make sure template path is correct
        'basic_pack': basic_pack,
        'premium_pack': premium_pack,
    })


# Payment Initiation View (Modified for redirect behavior)
@require_POST
def initiate_payment(request):
    # Manual authentication check for immediate redirect
    if not request.user.is_authenticated:
        next_url = request.build_absolute_uri(request.path)
        # Return a 200 OK, but with a login_url flag for JS to handle a redirect.
        # This prevents the 'fetch' from throwing an immediate error on 403.
        return JsonResponse({'login_url': f'{settings.LOGIN_URL}?next={next_url}'})
        
    plan_type_str = request.POST.get('plan_type') # 'Basic' or 'Premium'
    if not plan_type_str:
        return JsonResponse({'error': 'Plan type not provided.'}, status=400)

    plan_type_db = plan_type_str.upper() # Convert to 'BASIC' or 'PREMIUM' for DB lookup

    try:
        service_pack = ServicePack.objects.get(name=plan_type_db)
    except ServicePack.DoesNotExist:
        return JsonResponse({'error': 'Service pack not found.'}, status=404)

    # Calculate amount in paisa (Razorpay requires amount in smallest currency unit)
    amount_in_paisa = int(float(service_pack.price) * 100)

    try:
        with transaction.atomic():
            user_subscription = UserSubscription.objects.create(
                user=request.user,
                service_pack=service_pack,
                payment_status='PENDING',
                is_active=False,
            )

            razorpay_order = razorpay_client.order.create({
                'amount': amount_in_paisa,
                'currency': 'INR',
                'receipt': str(user_subscription.id),
                'payment_capture': '1'
            })

            user_subscription.transaction_id = razorpay_order['id']
            user_subscription.save()

            seeker_profile = None
            try:
                seeker_profile = SeekerProfile.objects.get(user=request.user)
            except SeekerProfile.DoesNotExist:
                logger.warning(f"SeekerProfile not found for user {request.user.id}. Prefill details might be incomplete.")

            return JsonResponse({
                'order_id': razorpay_order['id'],
                'amount': razorpay_order['amount'],
                'currency': razorpay_order['currency'],
                'key_id': settings.RAZORPAY_KEY_ID,
                'name': 'Naukri Clone Job Packs',
                'description': f'{service_pack.get_name_display()} Job Pack Subscription',
                'image': '',
                'prefill': {
                    'name': seeker_profile.full_name if seeker_profile else request.user.get_full_name() or request.user.username,
                    'email': request.user.email,
                    'contact': seeker_profile.mobile_number if seeker_profile and seeker_profile.mobile_number else ''
                },
                'notes': {
                    'user_id': request.user.id,
                    'subscription_id': user_subscription.id,
                    'plan_name': service_pack.get_name_display(),
                },
                'callback_url': request.build_absolute_uri('/payment-success-callback/'),
                'cancel_url': request.build_absolute_uri('/payment-failed/'),
            })

    except Exception as e:
        logger.error(f"Payment initiation failed for user {request.user.id}, plan {plan_type_db}: {e}", exc_info=True)
        return JsonResponse({'error': f'Failed to initiate payment: {e}'}, status=500)


# Payment Success Callback View (Keep as is)
@login_required
@require_POST
@csrf_exempt
def payment_success_callback(request):
    try:
        razorpay_payment_id = request.POST.get('razorpay_payment_id')
        razorpay_order_id = request.POST.get('razorpay_order_id')
        razorpay_signature = request.POST.get('razorpay_signature')

        params_dict = {
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature
        }

        # Verify Razorpay signature
        try:
            razorpay_client.utility.verify_payment_signature(params_dict)
        except Exception as e:
            logger.error(f"Signature verification failed: {e}")
            return JsonResponse({'status': 'payment_failed'}, status=400)

        with transaction.atomic():
            subscription = get_object_or_404(
                UserSubscription.objects.select_for_update(),
                transaction_id=razorpay_order_id,
                user=request.user
            )

            if subscription.payment_status == 'COMPLETED':
                return JsonResponse({'status': 'already_processed', 'redirect_url': '/dashboard/'})

            # 👇 This is the key logic that prevents overlapping subscriptions
            latest_active = UserSubscription.objects.filter(
                user=request.user,
                is_active=True,
                payment_status='COMPLETED',
                end_date__gte=timezone.now()
            ).order_by('-end_date').first()

            start_date = latest_active.end_date if latest_active else timezone.now()
            end_date = start_date + timezone.timedelta(days=subscription.service_pack.duration_days)

            subscription.start_date = start_date
            subscription.end_date = end_date
            subscription.payment_status = 'COMPLETED'
            subscription.is_active = True
            subscription.payment_gateway_response = request.POST.dict()
            subscription.save()

            send_purchase_confirmation_email(subscription)

            return JsonResponse({'status': 'success', 'redirect_url': '/dashboard/'})

    except Exception as e:
        logger.error(f"Payment callback error: {e}", exc_info=True)
        return JsonResponse({'status': 'error'}, status=500)

# Razorpay Webhook View (Keep as is)
@csrf_exempt
@require_POST
def razorpay_webhook(request):
    try:
        payload = request.body.decode('utf-8')
        webhook_signature = request.META.get('HTTP_X_RAZORPAY_SIGNATURE', '')

        if not hasattr(settings, 'RAZORPAY_WEBHOOK_SECRET') or not settings.RAZORPAY_WEBHOOK_SECRET:
            logger.error("RAZORPAY_WEBHOOK_SECRET is not set in settings.py. Webhook verification skipped.")
            return HttpResponse(status=500)

        try:
            razorpay_client.utility.verify_webhook_signature(payload, webhook_signature, settings.RAZORPAY_WEBHOOK_SECRET)
        except Exception as e:
            logger.error(f"Razorpay webhook signature verification failed: {e}")
            return HttpResponse(status=400)

        event = json.loads(payload)
        event_type = event['event']
        
        with transaction.atomic():
            if event_type == 'payment.captured':
                payment_entity = event['payload']['payment']['entity']
                order_id = payment_entity['order_id']
                amount = payment_entity['amount']

                try:
                    subscription = UserSubscription.objects.select_for_update().get(transaction_id=order_id)
                    
                    if subscription.payment_status == 'COMPLETED':
                        logger.info(f"Webhook: Order {order_id} already marked as COMPLETED. Ignoring.")
                        return HttpResponse(status=200)

                    expected_amount_paisa = int(float(subscription.service_pack.price) * 100)
                    if expected_amount_paisa != amount:
                        logger.warning(f"Webhook: Amount mismatch for order {order_id}. Expected {expected_amount_paisa}, got {amount}. Marking as FAILED.")
                        subscription.payment_status = 'FAILED'
                        subscription.is_active = False
                        subscription.payment_gateway_response = event
                        subscription.save()
                        return HttpResponse(status=400)

                    subscription.payment_status = 'COMPLETED'
                    subscription.is_active = True
                    subscription.end_date = timezone.now() + timezone.timedelta(days=subscription.service_pack.duration_days)
                    subscription.payment_gateway_response = event
                    subscription.save()

                    send_purchase_confirmation_email(subscription)
                    logger.info(f"Subscription {subscription.id} updated to COMPLETED via webhook for order {order_id}.")

                except UserSubscription.DoesNotExist:
                    logger.error(f"Webhook: No PENDING subscription found for order ID: {order_id}. It might be a duplicate, or an issue.")
                except Exception as e:
                    logger.error(f"Error processing 'payment.captured' webhook for order {order_id}: {e}", exc_info=True)

            elif event_type == 'payment.failed':
                payment_entity = event['payload']['payment']['entity']
                order_id = payment_entity.get('order_id')
                fail_reason = payment_entity.get('error_description')

                if order_id:
                    try:
                        subscription = UserSubscription.objects.select_for_update().get(transaction_id=order_id)
                        subscription.payment_status = 'FAILED'
                        subscription.is_active = False
                        subscription.payment_gateway_response = event
                        subscription.save()
                        logger.info(f"Subscription {subscription.id} updated to FAILED via webhook. Reason: {fail_reason}")
                    except UserSubscription.DoesNotExist:
                        logger.error(f"Failed webhook for unknown or already processed order ID: {order_id}")
                else:
                    logger.warning(f"Payment failed webhook received without order_id: {event}")
            
            return HttpResponse(status=200)

    except json.JSONDecodeError:
        logger.error("Invalid JSON payload received in webhook.")
        return HttpResponse(status=400)
    except Exception as e:
        logger.error(f"General error in Razorpay webhook: {e}", exc_info=True)
        return HttpResponse(status=500)


# Dashboard View (Requires Login)
@login_required
def user_dashboard(request):
    active_subscriptions = UserSubscription.objects.filter(
        user=request.user,
        is_active=True,
        payment_status='COMPLETED',
        end_date__gte=timezone.now()
    ).order_by('-start_date')

    current_pack = active_subscriptions.first().service_pack if active_subscriptions.exists() else None

    return render(request, 'jobs/dashboard.html', {
        'active_subscriptions': active_subscriptions,
        'current_pack': current_pack
    })


# Payment Failed View (Public, no login required)
def payment_failed(request):
    return render(request, 'jobs/payment_failed.html', {'message': 'Your payment could not be processed. Please try again.'})


# Email Sending Function (Helper)
def send_purchase_confirmation_email(user_subscription):
    subject = f"Your Job Search Pack Purchase Confirmation - {user_subscription.service_pack.get_name_display()}"
    
    context = {
        'user': user_subscription.user,
        'service_pack': user_subscription.service_pack,
        'start_date': user_subscription.start_date.strftime("%B %d, %Y %I:%M %p"),
        'end_date': user_subscription.end_date.strftime("%B %d, %Y %I:%M %p"),
        'features': [],
        'is_basic': user_subscription.service_pack.name == 'BASIC',
        'is_premium': user_subscription.service_pack.name == 'PREMIUM',
        'domain': settings.DOMAIN_NAME,
        'user_subscription': user_subscription,
    }

    pack = user_subscription.service_pack
    if pack.free_profile_competes_with_fewer:
        context['features'].append("Free Profile competes with 50,000 profiles only")
    if pack.rank_higher_search:
        context['features'].append("Rank Higher in Search results")
    if pack.profile_performance_boost:
        context['features'].append("3 times Higher Profile Performance")
    if pack.highlighted_profile:
        context['features'].append("Highlighted Profile in Naukri Database")
    if pack.priority_access_jobs:
        context['features'].append("Get Priority Access to jobs (within 24 hrs of being posted)")
    if pack.sms_job_alerts:
        context['features'].append("Receive profile based jobs on SMS")
    if pack.expand_job_search_company_websites:
        context['features'].append("Expand job search to openings posted on company websites")
    if pack.send_direct_message_recruiter:
        context['features'].append("Send Direct Message to any recruiter on Naukri")
    if pack.exclusive_access_confidential_jobs:
        context['features'].append("Exclusive access to recruiters having confidential jobs")
    if pack.guaranteed_jobs_interviews:
        context['features'].append("Guaranteed Jobs & Interviews")

    html_message = render_to_string('emails/purchase_confirmation.html', context)
    plain_message = strip_tags(html_message)

    try:
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [user_subscription.user.email],
            html_message=html_message,
            fail_silently=False,
        )
        logger.info(f"Confirmation email sent to {user_subscription.user.email} for {user_subscription.service_pack.name}.")
    except Exception as e:
        logger.error(f"Failed to send confirmation email to {user_subscription.user.email}: {e}")

        
@login_required
def user_dashboard(request):
    """
    Render the dashboard for the logged-in user, showing active subscriptions,
    current service pack, user profile, and applied jobs.
    """
    subscriptions = UserSubscription.objects.filter(
        user=request.user,
        is_active=True,
        payment_status='COMPLETED',
        end_date__gte=timezone.now()
    ).select_related('service_pack').order_by('-start_date')

    current_pack = subscriptions.first().service_pack if subscriptions.exists() else None

    applied = JobApplication.objects.filter(seeker=request.user).select_related('job')

    # Safely get the user profile, or None if it doesn't exist
    profile = getattr(request.user, 'seekerprofile', None)

    return render(request, 'jobs/dashboard.html', {
        'active_subscriptions': subscriptions,
        'current_pack': current_pack,
        'user_profile': profile,
        'applied_jobs': applied,
    })


@login_required
def edit_profile(request):
    # profile = request.user
    profile = SeekerProfile.objects.filter(user=request.user).first()
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=profile )
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('jobs:dashboard')
    form = ProfileUpdateForm(instance=profile)
    print(form)
    print(profile)
    return render(request, 'jobs/edit_profile.html', {'form': form})


@login_required
def upload_resume(request):
    profile = SeekerProfile.objects.filter(user=request.user).first()

    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Resume uploaded successfully.")
            return redirect('jobs:dashboard')
    else:
        form = ResumeUploadForm(instance=profile) 
    return render(request, 'jobs/upload_resume.html', {'form': form})


from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import Job
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
@login_required
def apply_to_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.method == 'POST':
        resume_file = request.FILES.get('resume')  # optional custom upload
        try:
            job.apply(user=request.user, resume_file=resume_file)
            messages.success(request, "Application submitted successfully!")
            subject = f"Application Received: {job.title}"
            from_email = settings.DEFAULT_FROM_EMAIL
            html_message = render_to_string("emails/job_application_email.html", {
                'user': request.user,
                'job': job,
            })
            recipient_list = [request.user.email]
            email = EmailMultiAlternatives(subject, '', from_email, recipient_list)
            email.attach_alternative(html_message, "text/html")
            email.send()
            print("hello world")
        except ValidationError as ve:
            messages.warning(request, str(ve))
        except Exception as e:
            messages.error(request, f"Something went wrong: {str(e)}")
    return redirect('jobs:job_detail', job_id=job.id)


