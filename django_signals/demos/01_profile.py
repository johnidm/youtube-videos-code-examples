from django.contrib.auth import get_user_model

from accounts.models import UserProfile

User = get_user_model()

user = User.objects.create_user("ana", "ana@example.com", "a-long-demo-password")
print("profile exists after create_user:", UserProfile.objects.filter(user=user).exists())
print("profiles in the database:", UserProfile.objects.count())

user.email = "ana@new-domain.example.com"
user.save()
print("profiles after a second save():", UserProfile.objects.count())
print("str(user.profile):", user.profile)
