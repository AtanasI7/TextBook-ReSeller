from accounts.models import Profile


def test_profile_is_created_with_user(user):
    assert isinstance(user.profile, Profile)


def test_profile_has_empty_defaults(user):
    assert user.profile.display_name == ""
    assert user.profile.city == ""
    assert user.profile.rating_avg == 0


def test_saving_user_again_keeps_one_profile(user):
    user.is_verified = True

    user.save()

    assert Profile.objects.filter(user=user).count() == 1


def test_deleting_user_deletes_profile(user):
    profile_id = user.profile.id

    user.delete()

    assert not Profile.objects.filter(id=profile_id).exists()


def test_profile_str_uses_display_name(user):
    user.profile.display_name = "Ivan"

    assert str(user.profile) == "Ivan"


def test_profile_str_falls_back_to_email(user):
    assert str(user.profile) == "ivan@example.com"
