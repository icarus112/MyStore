from enum import Enum

class LogEntityType(str, Enum):
    PRODUCT = "product"
    COMPETITOR_PRICE = "competitor_price"
    REPRICING = "repricing"
    SYNC_STOCK = "sync_stock"
    SYNC_AVITO = "sync_avito"
    SYSTEM = "system"


class LogAction(str, Enum):
    CREATED = "created"
    UPDATED = "updated"
    DELETED = "deleted"
    STARTED = "started"
    COMPLETED = "completed"
    FAILED = "failed"
    CALCULATED = "calculated"

class PRICE_CHANGE_ENUM(str, Enum):
    CHANGE_CUR_PRICE = "изменение действующей цены"
    CHANGE_MIN_PRICE = "изменение минимальной цены, и смещение действующей цены по этой причине"