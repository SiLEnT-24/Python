from django.contrib.auth.hashers import check_password, make_password
from django.utils.crypto import constant_time_compare


def verify_user_password(user, raw_password, upgrade_legacy=True):
    if not raw_password:
        return False
    if check_password(raw_password, user.pwd):
        return True

    if constant_time_compare(raw_password, user.pwd):
        if upgrade_legacy:
            user.pwd = make_password(raw_password)
            user.save(update_fields=["pwd"])
        return True

    return False
