from enum import Enum

# if "current_price" in patch:
#     reasons.append("изменение действующей цены")
#
# if "min_price" in patch:
#     reasons.append("изменение минимальной цены")
# reason = "; ".join(reasons)
#
# return reason
class PRICE_CHANGE_ENUM(str, Enum):
    CHANGE_CUR_PRICE = "изменение действующей цены"
    CHANGE_MIN_PRICE = "изменение минимальной цены, и смещение действующей цены по этой причине"