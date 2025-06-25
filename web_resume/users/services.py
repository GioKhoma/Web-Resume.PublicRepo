from django.core.mail import send_mail
from .models import EmailVerificationCode
import random

def send_verification_code(user):
    code = f"{random.randint(100000, 999999)}"
    EmailVerificationCode.objects.create(user=user, code=code)

    send_mail(
        "Your verification code",
        f"Your verification code is: {code}",
        "no-reply@yourdomain.com",  
        [user.email],
    )
