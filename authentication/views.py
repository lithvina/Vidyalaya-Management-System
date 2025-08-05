from django.shortcuts import render, redirect
from django.urls import reverse
from django.db import connection
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.hashers import check_password, make_password
from django.core.cache import cache
from django.utils import timezone
from datetime import datetime, timedelta
import time


LOCKOUT_TIMEOUT = 300  # 30 seconds lockout time

def custom_login(request):
    lockout = False
    lockout_message = ""

    if request.method == "POST":
        username = request.POST.get("username").lower().strip()
        password = request.POST.get("password")

        if username:
            attempt_key = f"failed_attempts_{username}"
            lockout_key = f"lockout_until_{username}"

            # Already locked out
            if cache.get(lockout_key):
                request.session['lockout'] = True
                request.session['lockout_user'] = username
                return redirect(reverse("login"))

            # Process password check
            if password:
                failed_attempts = cache.get(attempt_key, 0)

                with connection.cursor() as cursor:
                    cursor.execute("SELECT id, password FROM custom_admin_users WHERE LOWER(username)=%s", [username])
                    user = cursor.fetchone()

                if user:
                    user_id, stored_hashed_password = user
                    time.sleep(1)  # brute-force delay

                    if check_password(password, stored_hashed_password):
                        request.session["admin_id"] = user_id
                        cache.delete(attempt_key)
                        cache.delete(lockout_key)
                        return redirect("admin_dashboard")
                    else:
                        failed_attempts += 1
                        cache.set(attempt_key, failed_attempts, timeout=LOCKOUT_TIMEOUT)

                        if failed_attempts >= 3:
                            cache.set(lockout_key, True, timeout=LOCKOUT_TIMEOUT)
                            lockout_until = datetime.now() + timedelta(seconds=LOCKOUT_TIMEOUT)
                            request.session['lockout'] = True
                            request.session['lockout_user'] = username
                            request.session['lockout_until'] = lockout_until.isoformat()  # ISO 8601 format
                            return redirect(reverse("login"))

                        else:
                            attempts_left = 3 - failed_attempts
                            request.session['login_error'] = f"Invalid username or password! {attempts_left} attempts left."
                else:
                    request.session['login_error'] = "User does not exist"

        return redirect(reverse("login"))

    # ----- GET method -----
    if request.session.get('lockout'):
        username = request.session.get('lockout_user')
        lockout_until_str = request.session.get('lockout_until')
        if username and lockout_until_str:
            lockout_until = datetime.fromisoformat(lockout_until_str)  # Convert back from ISO format
            now = datetime.now()

            if lockout_until > now:
                lockout = True
                lockout_message = f"Too many failed attempts! Try again after 5 minutes."
                lockout_expiry = lockout_until.isoformat()
            else:
                # Clear session values
                request.session.pop('lockout', None)
                request.session.pop('lockout_user', None)
                request.session.pop('lockout_until', None)
                return redirect(reverse("login"))


    # Display error if exists
    if request.session.get('login_error'):
        messages.error(request, request.session['login_error'])
        request.session.pop('login_error')

    return render(request, "authentication/login.html", {
        "page_name": "login",
        "lockout": lockout,
        "lockout_message": lockout_message,
        "lockout_expiry": lockout_expiry if lockout else None,  #  Pass ISO timestamp
    })


def custom_logout(request):
    logout(request) 
    request.session.flush()  # Clear session
    return redirect("login")

def admin_dashboard(request):
    if "admin_id" not in request.session:
        return redirect("login")  # Redirect if not logged in
    return render(request, "authentication/admin_dashboard.html")


def reset_password(request):
    if request.method == "POST":
        entered_key = request.POST.get("secret_key")
        username = request.POST.get("username")
        new_password = request.POST.get("new_password")
        normalized_username = username.lower()

        attempt_key = "failed_reset_attempts_combined"
        failed_attempts = cache.get(attempt_key, 0)

        lockout_expiry = request.session.get("lockout_expiry")
        now = timezone.now()

        if lockout_expiry:
            expiry_time = datetime.fromisoformat(lockout_expiry)
            if timezone.is_naive(expiry_time):
                expiry_time = timezone.make_aware(expiry_time)

            if now < expiry_time:
                request.session["lockout_active"] = True
                return redirect("reset_password")
            else:
                request.session.pop("lockout_expiry", None)
                request.session.pop("lockout_active", None)

        with connection.cursor() as cursor:
            cursor.execute("SELECT hashed_secret_code FROM developer_secrets LIMIT 1")
            result = cursor.fetchone()
            if not result:
                messages.error(request, "Developer Secret Code is not set!")
                return redirect("reset_password")

            stored_hashed_key = result[0]
            secret_valid = check_password(entered_key, stored_hashed_key)

            cursor.execute("SELECT id FROM custom_admin_users WHERE LOWER(username)=%s", [normalized_username])
            user = cursor.fetchone()
            user_exists = user is not None

            if not secret_valid or not user_exists:
                failed_attempts += 1
                cache.set(attempt_key, failed_attempts, timeout=300)  # 30-sec lockout

                attempts_left = 3 - failed_attempts
                if attempts_left > 0:
                    messages.error(request, f"Invalid credentials! {attempts_left} attempts left.")
                else:
                    if not request.session.get("lockout_expiry"):
                            expiry = timezone.now() + timedelta(minutes=5)
                            request.session["lockout_expiry"] = expiry.isoformat()
                            request.session["lockout_active"] = True

                return redirect("reset_password")

            # Reset password
            hashed_password = make_password(new_password)
            try:
                cursor.execute(
                    "UPDATE custom_admin_users SET password=%s WHERE LOWER(username)=%s",
                    [hashed_password, normalized_username]
                )
                connection.commit()
                cache.delete(attempt_key)
                messages.success(request, "Password has been reset successfully!")
                return redirect("reset_password")
            except Exception as e:
                print("Password update error:", e)
                messages.error(request, "Something went wrong while updating the password.")

    #  GET request: Always return the form
        # GET request: Always return the form
    lockout_expiry = request.session.get("lockout_expiry")
    lockout_active = False
    expiry_time = None

    if lockout_expiry:
        expiry_time = datetime.fromisoformat(lockout_expiry)
        if timezone.is_naive(expiry_time):
            expiry_time = timezone.make_aware(expiry_time)

        if timezone.now() < expiry_time:
            lockout_active = True
        else:
            request.session.pop("lockout_expiry", None)
            request.session.pop("lockout_active", None)
            expiry_time = None

    return render(
        request,
        "authentication/reset_password.html",
        {
            "lockout_active": lockout_active,
            "lockout_expiry_time": expiry_time.isoformat() if expiry_time else None
        }
    )


def change_password(request):
    if "admin_id" not in request.session:
        return render(request, "authentication/change_password.html", {"error": "Unauthorized access. Please log in."})

    admin_id = request.session["admin_id"]

    if request.method == "POST":
        current_password = request.POST.get("current_password")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        with connection.cursor() as cursor:
            cursor.execute("SELECT password FROM custom_admin_users WHERE id=%s", [admin_id])
            user = cursor.fetchone()

        if not user:
            return render(request, "authentication/change_password.html", {"error": "User not found."})

        stored_hashed_password = user[0]

        if not check_password(current_password, stored_hashed_password):
            return render(request, "authentication/change_password.html", {"error": "Current password is incorrect."})

        if new_password != confirm_password:
            return render(request, "authentication/change_password.html", {"error": "New passwords do not match."})

        if check_password(new_password, stored_hashed_password):
            return render(request, "authentication/change_password.html", {"error": "New password cannot be the same as the old password."})

        hashed_password = make_password(new_password)

        with connection.cursor() as cursor:
            cursor.execute("UPDATE custom_admin_users SET password=%s WHERE id=%s", [hashed_password, admin_id])
            connection.commit()

        return render(request, "authentication/change_password.html", {"success": "Password changed successfully."})

    return render(request, "authentication/change_password.html")

def keep_alive(request):
    if 'admin_id' in request.session:  # or whatever key you use for login
        request.session.modified = True  # refresh session expiry
        return HttpResponse("Session extended")
    return HttpResponse("Not logged in", status=401)