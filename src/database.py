"""
資料庫模組
使用 Peewee ORM 存儲監控數據
"""
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
import logging

from peewee import (
    SqliteDatabase, Model, CharField, FloatField, IntegerField,
    DateTimeField, BooleanField, TextField
)

from config import DB_PATH

logger = logging.getLogger(__name__)

# 確保目錄存在
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# 初始化資料庫
db = SqliteDatabase(DB_PATH)


class BaseModel(Model):
    class Meta:
        database = db


class Stock(BaseModel):
    """股票資料表"""
    symbol = CharField(unique=True)
    name = CharField(null=True)
    exchange = CharField(default="TWSE")
    sector = CharField(null=True)
    added_at = DateTimeField(default=datetime.now)
    notes = TextField(null=True)


class PriceAlert(BaseModel):
    """價格警報記錄"""
    stock = ForeignKeyField(Stock, backref='alerts')
    alert_type = CharField()  # price_up, price_down, rsi_overbought, rsi_oversold
    price_before = FloatField()
    price_after = FloatField()
    change_percent = FloatField()
    message = TextField()
    sent_at = DateTimeField(default=datetime.now)
    acknowledged = BooleanField(default=False)


class AnalysisRecord(BaseModel):
    """分析記錄"""
    stock = ForeignKeyField(Stock, backref='analyses')
    analysis_type = CharField()  # technical, fundamental, sentiment, full
    result = TextField()  # JSON string
    created_at = DateTimeField(default=datetime.now)


class MarketSnapshot(BaseModel):
    """市場快照"""
    timestamp = DateTimeField(default=datetime.now)
    index_symbol = CharField()
    index_value = FloatField()
    change_percent = FloatField()
    volume = IntegerField()
    notes = TextField(null=True)


def init_db():
    """初始化資料庫表"""
    db.connect()
    db.create_tables([Stock, PriceAlert, AnalysisRecord, MarketSnapshot], safe=True)
    db.close()
    logger.info("資料庫初始化完成")


def get_stock_by_symbol(symbol: str) -> Optional[Stock]:
    """根據代碼獲取股票"""
    try:
        return Stock.get(Stock.symbol == symbol)
    except Stock.DoesNotExist:
        return None


def add_stock(symbol: str, name: str = None, **kwargs) -> Stock:
    """添加股票到監控清單"""
    stock, created = Stock.get_or_create(
        symbol=symbol,
        defaults={'name': name, **kwargs}
    )
    if not created and name:
        stock.name = name
        stock.save()
    return stock


def get_all_stocks() -> List[Stock]:
    """獲取所有監控股票"""
    return list(Stock.select())


def add_price_alert(stock: Stock, alert_type: str, price_before: float,
                    price_after: float, change_percent: float, message: str) -> PriceAlert:
    """記錄價格警報"""
    return PriceAlert.create(
        stock=stock,
        alert_type=alert_type,
        price_before=price_before,
        price_after=price_after,
        change_percent=change_percent,
        message=message
    )


def get_recent_alerts(stock: Stock = None, hours: int = 24) -> List[PriceAlert]:
    """獲取最近的警報"""
    from datetime import timedelta

    query = PriceAlert.select().where(
        PriceAlert.sent_at >= datetime.now() - timedelta(hours=hours)
    )

    if stock:
        query = query.where(PriceAlert.stock == stock)

    return list(query.order_by(PriceAlert.sent_at.desc()))


def save_analysis(stock: Stock, analysis_type: str, result: Dict) -> AnalysisRecord:
    """保存分析結果"""
    import json

    return AnalysisRecord.create(
        stock=stock,
        analysis_type=analysis_type,
        result=json.dumps(result)
    )


def get_latest_analysis(stock: Stock, analysis_type: str = None) -> Optional[Dict]:
    """獲取最新分析結果"""
    import json

    query = AnalysisRecord.select().where(AnalysisRecord.stock == stock)

    if analysis_type:
        query = query.where(AnalysisRecord.analysis_type == analysis_type)

    try:
        record = query.order_by(AnalysisRecord.created_at.desc()).get()
        return json.loads(record.result)
    except AnalysisRecord.DoesNotExist:
        return None


# 初始化
init_db()
