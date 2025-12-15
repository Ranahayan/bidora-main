from celery import shared_task
from django.utils import timezone


@shared_task
def cleanup_expired_codes():
    """Deactivate expired referral codes."""
    from .models import ReferralCode

    expired_codes = ReferralCode.objects.filter(
        status=ReferralCode.Status.ACTIVE,
        expiry_date__lt=timezone.now().date()
    )

    count = expired_codes.update(status=ReferralCode.Status.INACTIVE)

    return f'Deactivated {count} expired referral codes.'


@shared_task
def generate_referral_report(referral_person_id):
    """Generate a report for a referral person."""
    from .models import ReferralPerson, ReferralUsage

    try:
        person = ReferralPerson.objects.get(id=referral_person_id)

        # Gather statistics
        usages = ReferralUsage.objects.filter(referral_person=person)

        report = {
            'person_name': person.name,
            'person_email': person.email,
            'total_orders': usages.count(),
            'total_sales': sum(u.order_total for u in usages),
            'total_discount': sum(u.discount_given for u in usages),
        }

        # TODO: Generate PDF or Excel report
        # TODO: Send email with report

        return report
    except ReferralPerson.DoesNotExist:
        return None
