"""
JSONEncoder personalizado para manejar tipos especiales como Decimal
"""

import json
from decimal import Decimal
from datetime import datetime, date

class DecimalEncoder(json.JSONEncoder):
    """Encoder JSON que maneja Decimal, datetime y otros tipos"""
    
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        elif isinstance(obj, (datetime, date)):
            return obj.isoformat()
        return super().default(obj)

def safe_json_dumps(data, **kwargs):
    """Wrapper seguro para json.dumps que maneja Decimals"""
    return json.dumps(data, cls=DecimalEncoder, **kwargs)
