import json

from models import BinCode

BINLIST_RESPONSE = '''{
    "count": 1,
    "_embedded": {
        "cards": [{
            "bin": "420000",
            "scheme": {
              "name": "Visa"
            },
            "range": {
              "type": "account"
            },
            "product": {
              "name": "Visa Classic",
              "segment": "consumer"
            },
            "account": {
              "funding": "debit",
              "country": {
                "code": "DK"
              },
              "currency": {
                "code": "DKK"
              }
            },
            "issuer": {
              "name": "Foreningen Af Danske Kortudstedere F.M.B.A"
            },
            "fast_funds": {
              "domestic": false,
              "cross_border": false
            }
          }
        ]
    }
}'''


BINCODE_RESPONSE = '''{
            "bin": "420000",
            "bank": "Foreningen Af Danske Kortudstedere F.M.B.A",
            "card": "Visa",
            "type": "DEBIT",
            "level": "Visa Classic",
            "country": "Denmark",
            "countrycode": "DK",
            "website": "HTTPS://ONLINE.CITIBANK.COM/",
            "phone": "1-800-374-9700",
            "valid": "true"
        }'''


SERVICE_RESPONSE = {
    "bin": "420000",
    "bank": "Foreningen Af Danske Kortudstedere F.M.B.A",
    "card_type": "DEBIT",
    "level": "Visa Classic",
    "country": "DK",
    "payment_system": "Visa",
    "valid": True,
    "is_synced": True
}

FORMED_DATA_FROM_SERVICE = SERVICE_RESPONSE.copy()
FORMED_DATA_FROM_SERVICE.pop('is_synced')

SERVICE_RESPONSE_LIST = json.loads('''{
    "page": 2,
    "size": 2,
    "result": [
        {
            "bin": "520000",
            "bank": "PUBLIC BANK BERHAD",
            "card_type": "CREDIT",
            "level": "STANDARD",
            "country": "MY",
            "payment_system": "MASTERCARD",
            "valid": true,
            "is_synced": true
        },
        {
            "bin": "520005",
            "bank": "",
            "card_type": "",
            "level": "",
            "country": "",
            "payment_system": "",
            "valid": false,
            "is_synced": false
        }
    ]
}''')

BIN_OBJECT = BinCode(
    **SERVICE_RESPONSE
)

UPDATED_BIN_OBJ = SERVICE_RESPONSE.copy()
UPDATED_BIN_OBJ.update({'payment_system': 'MASTERCARD'})
