from async_factory_boy.factory.sqlalchemy import AsyncSQLAlchemyFactory
from faker import Faker

from models import BinCode

fake = Faker()


class BincodeFactory(AsyncSQLAlchemyFactory):
    class Meta:
        model = BinCode

    bin = fake.credit_card_number()[:6]
    card_type = fake.text(6)
    level = fake.text(6)
    country = fake.country_code()
    payment_system = fake.credit_card_provider()
    bank = fake.company()
