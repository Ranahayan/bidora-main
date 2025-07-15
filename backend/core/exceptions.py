from rest_framework import status
from rest_framework.exceptions import APIException


class BadRequest(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Bad request.'
    default_code = 'bad_request'


class ConflictError(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = 'Conflict occurred.'
    default_code = 'conflict'


class BiddingClosed(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Bidding has ended.'
    default_code = 'bidding_closed'


class BidTooLow(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Bid amount is too low.'
    default_code = 'bid_too_low'


class InvalidReferralCode(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Invalid or expired referral code.'
    default_code = 'invalid_referral_code'


class InsufficientStock(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Insufficient stock available.'
    default_code = 'insufficient_stock'


class PaymentDeadlineExpired(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Payment deadline has expired.'
    default_code = 'payment_deadline_expired'
