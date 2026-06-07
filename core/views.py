from django.shortcuts import render
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.decorators.cache import never_cache

from django.views.decorators.http import require_GET, require_POST
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from pathlib import Path
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
import json

try:
    import stripe
    stripe_available = True
except ImportError:
    stripe_available = False

from .models import UserProfile

# Initialize Stripe if available
if stripe_available:
    stripe.api_key = settings.STRIPE_SECRET_KEY


@never_cache
def hub_page(request: HttpRequest):
    """Serve the Hub page (landing page after login)."""
    ctx = {
        "user": request.user if request.user.is_authenticated else None,
    }
    return render(request, "core/hub.html", ctx)


@never_cache
def sim_page(request: HttpRequest):
    """Serve the simulation page (with lock/unlock UI) via Django templates."""
    ctx = {
        "stripe_public_key": getattr(settings, "STRIPE_PUBLISHABLE_KEY", "pk_test_YOUR_PUBLISHABLE_KEY_HERE"),
        "user": request.user if request.user.is_authenticated else None,
    }
    return render(request, "core/sim.html", ctx)


@never_cache
def results_page(request: HttpRequest):
    """Serve the Results page."""
    ctx = {
        "user": request.user if request.user.is_authenticated else None,
    }
    return render(request, "core/results.html", ctx)


@never_cache
def account_page(request: HttpRequest):
    """Serve the Account page."""
    ctx = {
        "user": request.user if request.user.is_authenticated else None,
    }
    return render(request, "core/account.html", ctx)



@require_GET
def sim_access(request: HttpRequest):
    """Return whether current user is allowed to run the simulation.

    Authentication: we use Django auth session (after frontend login).
    If user has no UserProfile yet, default plan is created on the fly.

    Response: { allowed: bool, plan: 'standard'|'professional'|'enterprise', stripe_public_key: str }
    """
    # Get username from session storage (frontend login)
    username = request.session.get('ukbic_user')
    
    if not username and request.user.is_authenticated:
        username = request.user.username
    
    if not username:
        return JsonResponse({
            "allowed": False, 
            "plan": None,
            "stripe_public_key": settings.STRIPE_PUBLISHABLE_KEY
        })
    
    # Get or create user and profile
    from django.contrib.auth import get_user_model
    UserModel = get_user_model()
    user, created = UserModel.objects.get_or_create(username=username)
    
    if created:
        # Save to session for future requests
        request.session['ukbic_user'] = username
    
    profile, _ = UserProfile.objects.get_or_create(user=user)

    # Simple rule for now: all plans can access; later you can restrict.
    allowed = True  # Temporarily allow all access for testing
    
    return JsonResponse({
        "allowed": allowed, 
        "plan": profile.plan,
        "stripe_public_key": settings.STRIPE_PUBLISHABLE_KEY
    })


@csrf_exempt
@require_POST
def create_payment_intent(request: HttpRequest):
    """Create a Stripe PaymentIntent for the selected plan."""
    if not stripe_available:
        return JsonResponse({"error": "Stripe not available"}, status=503)
    
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    plan = payload.get("plan", "standard")
    
    if plan not in settings.PRICING:
        return JsonResponse({"error": "Invalid plan"}, status=400)
    
    pricing = settings.PRICING[plan]
    
    try:
        # Create PaymentIntent
        payment_intent = stripe.PaymentIntent.create(
            amount=pricing['price'],
            currency="gbp",
            metadata={
                'plan': plan,
                'description': pricing['description']
            },
            automatic_payment_methods={
                'enabled': True,
            },
        )
        
        return JsonResponse({
            "client_secret": payment_intent.client_secret,
            "amount": pricing['price'],
            "currency": "gbp",
            "plan": plan,
            "display_price": pricing['display_price']
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
@require_POST
def confirm_payment(request: HttpRequest):
    """Confirm payment and unlock simulation access."""
    if not stripe_available:
        return JsonResponse({"error": "Stripe not available"}, status=503)
    
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    payment_intent_id = payload.get("payment_intent_id")
    plan = payload.get("plan")
    username = payload.get("username")
    
    if not payment_intent_id or not plan or not username:
        return JsonResponse({"error": "Missing required fields"}, status=400)
    
    try:
        # Verify the payment intent with Stripe
        payment_intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        
        if payment_intent.status != 'succeeded':
            return JsonResponse({
                "ok": False, 
                "error": "Payment not completed",
                "status": payment_intent.status
            }, status=400)
        
        # Get or create user
        from django.contrib.auth import get_user_model
        UserModel = get_user_model()
        user, _ = UserModel.objects.get_or_create(username=username)
        
        # Update user's plan
        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.plan = plan
        profile.save(update_fields=["plan"])
        
        # Set session flags
        request.session["degass_unlocked"] = True
        request.session["degass_plan"] = plan
        request.session["ukbic_user"] = username
        
        return JsonResponse({
            "ok": True, 
            "plan": plan,
            "message": "Payment successful! Simulation access unlocked."
        })
        
    except stripe.error.StripeError as e:
        return JsonResponse({"error": f"Stripe error: {str(e)}"}, status=500)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
@require_POST
def payment_submit_dummy(request: HttpRequest):
    """Dummy payment endpoint (fallback for testing without Stripe).

    Accepts JSON with:
      - plan: required ('standard'|'professional'|'enterprise')
      - card_number, exp_month, exp_year, cvc: accepted but not validated

    Creates/updates the user's plan and marks unlock.
    """
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        payload = {}

    plan = payload.get("plan", UserProfile.PLAN_STANDARD)
    username = payload.get("username")
    
    if not username:
        return JsonResponse(
            {"ok": False, "error": "not_authenticated"},
            status=401,
        )

    if plan not in {
        UserProfile.PLAN_STANDARD,
        UserProfile.PLAN_PROFESSIONAL,
        UserProfile.PLAN_ENTERPRISE,
    }:
        plan = UserProfile.PLAN_STANDARD

    from django.contrib.auth import get_user_model
    UserModel = get_user_model()
    user, _ = UserModel.objects.get_or_create(username=username)
    
    profile, _ = UserProfile.objects.get_or_create(user=user)
    profile.plan = plan
    profile.save(update_fields=["plan"])

    # Unlock flag
    request.session["degass_unlocked"] = True
    request.session["degass_plan"] = plan
    request.session["ukbic_user"] = username
    
    return JsonResponse({"ok": True, "plan": plan})


@csrf_exempt
@require_POST
def payment_return(request: HttpRequest):
    """Return handler to simulate Stripe redirect back.

    If session says unlocked, we respond allowed=true.
    """
    unlocked = bool(request.session.get("degass_unlocked"))
    plan = request.session.get("degass_plan")
    return JsonResponse({"ok": True, "allowed": unlocked, "plan": plan})


@csrf_exempt
@require_POST
def auth_login(request: HttpRequest):
    """Login endpoint for the standalone HTML frontend.

    Accepts JSON:
      - username
      - password

    Returns: { ok: true, user: username } or { ok: false }
    """
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        payload = {}

    username = payload.get("username")
    password = payload.get("password")
    
    if not username or not password:
        return JsonResponse({"ok": False, "error": "missing_credentials"}, status=400)

    # For testing, allow embedded credentials directly
    # In production, you'd want to use Django authentication only
    test_creds = {"admin": "admin", "helen": "walker", "andrew": "robinson"}
    if username in test_creds and test_creds[username] == password:
        from django.contrib.auth import get_user_model
        UserModel = get_user_model()
        user, created = UserModel.objects.get_or_create(username=username)
        if created or not user.check_password(password):
            user.set_password(password)
            user.save()
    else:
        # Try Django authentication for other users
        user = authenticate(request, username=username, password=password)
        if user is None:
            return JsonResponse({"ok": False, "error": "invalid_credentials"}, status=401)

    # Login user (creates session)
    login(request, user)
    
    # Ensure profile exists
    UserProfile.objects.get_or_create(user=user)
    
    # Store username in session for frontend
    request.session['ukbic_user'] = username

    return JsonResponse({"ok": True, "user": username, "redirect": "/sim/"})