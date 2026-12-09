from ninja import Schema
from typing import Optional
from decimal import Decimal

class PaymentInitiateOut(Schema):
    order_id: str
    amount: int
    currency: str
    application_id: int
    razorpay_key: str

class PaymentVerifyIn(Schema):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str

class PaymentHistoryOut(Schema):
    id: int
    installment_type: str
    amount: Decimal
    status: str
    razorpay_payment_id: Optional[str]
    created_at: str

class CampaignPublishIn(Schema):
    title: str
    description: Optional[str] = ""