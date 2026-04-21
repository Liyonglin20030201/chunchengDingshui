from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models import (
    User, Category, Product, CartItem, Address, 
    Store, Order, OrderItem, Banner, Announcement
)
from passlib.context import CryptContext
from datetime import datetime

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def init_database():
    print("正在初始化数据库...")
    Base.metadata.create_all(bind=engine)
    
    db: Session = SessionLocal()
    try:
        if db.query(User).count() == 0:
            print("正在创建初始用户...")
            users = [
                User(
                    username="admin",
                    phone="13800138000",
                    hashed_password=get_password_hash("123456"),
                    is_admin=True,
                    created_at=datetime.now()
                ),
                User(
                    username="testuser",
                    phone="13800138001",
                    hashed_password=get_password_hash("123456"),
                    is_admin=False,
                    created_at=datetime.now()
                )
            ]
            db.add_all(users)
            db.commit()
            print("初始用户创建完成：admin/123456, testuser/123456")
        
        if db.query(Category).count() == 0:
            print("正在创建商品分类...")
            categories = [
                Category(name="桶装水", description="各类品牌桶装饮用水", sort_order=1),
                Category(name="瓶装水", description="瓶装矿泉水、纯净水", sort_order=2),
                Category(name="饮料", description="各类碳酸饮料、果汁", sort_order=3),
                Category(name="茶具", description="茶具、饮水机配件", sort_order=4)
            ]
            db.add_all(categories)
            db.commit()
            print("商品分类创建完成")
        
        if db.query(Product).count() == 0:
            print("正在创建商品数据...")
            categories = db.query(Category).all()
            category_map = {c.name: c.id for c in categories}
            
            products = [
                Product(
                    name="农夫山泉桶装水",
                    description="农夫山泉天然弱碱性桶装水，18.9L大容量，适合家庭和办公使用",
                    price=28.0,
                    original_price=35.0,
                    stock=100,
                    category_id=category_map.get("桶装水"),
                    image="",
                    unit="桶",
                    capacity="18.9L",
                    brand="农夫山泉",
                    is_active=True,
                    is_hot=True,
                    is_new=False,
                    sort_order=1,
                    created_at=datetime.now()
                ),
                Product(
                    name="怡宝桶装纯净水",
                    description="怡宝纯净水桶装，采用先进净水技术，口感甘甜",
                    price=25.0,
                    original_price=30.0,
                    stock=150,
                    category_id=category_map.get("桶装水"),
                    image="",
                    unit="桶",
                    capacity="18.9L",
                    brand="怡宝",
                    is_active=True,
                    is_hot=True,
                    is_new=False,
                    sort_order=2,
                    created_at=datetime.now()
                ),
                Product(
                    name="娃哈哈桶装水",
                    description="娃哈哈桶装纯净水，国民品牌，品质保证",
                    price=22.0,
                    original_price=28.0,
                    stock=200,
                    category_id=category_map.get("桶装水"),
                    image="",
                    unit="桶",
                    capacity="18.9L",
                    brand="娃哈哈",
                    is_active=True,
                    is_hot=False,
                    is_new=True,
                    sort_order=3,
                    created_at=datetime.now()
                ),
                Product(
                    name="景田百岁山桶装水",
                    description="景田百岁山天然矿泉水，源自地下深层矿脉",
                    price=32.0,
                    original_price=38.0,
                    stock=80,
                    category_id=category_map.get("桶装水"),
                    image="",
                    unit="桶",
                    capacity="18.9L",
                    brand="景田百岁山",
                    is_active=True,
                    is_hot=True,
                    is_new=False,
                    sort_order=4,
                    created_at=datetime.now()
                ),
                Product(
                    name="农夫山泉瓶装水",
                    description="农夫山泉天然弱碱性瓶装水，550ml*24瓶整箱",
                    price=48.0,
                    original_price=55.0,
                    stock=500,
                    category_id=category_map.get("瓶装水"),
                    image="",
                    unit="箱",
                    capacity="550ml*24瓶",
                    brand="农夫山泉",
                    is_active=True,
                    is_hot=True,
                    is_new=False,
                    sort_order=1,
                    created_at=datetime.now()
                ),
                Product(
                    name="怡宝瓶装纯净水",
                    description="怡宝瓶装纯净水，550ml*24瓶整箱装",
                    price=42.0,
                    original_price=48.0,
                    stock=600,
                    category_id=category_map.get("瓶装水"),
                    image="",
                    unit="箱",
                    capacity="550ml*24瓶",
                    brand="怡宝",
                    is_active=True,
                    is_hot=False,
                    is_new=True,
                    sort_order=2,
                    created_at=datetime.now()
                ),
                Product(
                    name="农夫山泉大瓶水",
                    description="农夫山泉天然弱碱性水，1.5L*12瓶大瓶装",
                    price=55.0,
                    original_price=65.0,
                    stock=300,
                    category_id=category_map.get("瓶装水"),
                    image="",
                    unit="箱",
                    capacity="1.5L*12瓶",
                    brand="农夫山泉",
                    is_active=True,
                    is_hot=False,
                    is_new=False,
                    sort_order=3,
                    created_at=datetime.now()
                ),
                Product(
                    name="可口可乐",
                    description="可口可乐碳酸饮料，330ml*24罐整箱",
                    price=72.0,
                    original_price=80.0,
                    stock=400,
                    category_id=category_map.get("饮料"),
                    image="",
                    unit="箱",
                    capacity="330ml*24罐",
                    brand="可口可乐",
                    is_active=True,
                    is_hot=True,
                    is_new=False,
                    sort_order=1,
                    created_at=datetime.now()
                ),
                Product(
                    name="雪碧",
                    description="雪碧柠檬味碳酸饮料，330ml*24罐整箱",
                    price=72.0,
                    original_price=80.0,
                    stock=400,
                    category_id=category_map.get("饮料"),
                    image="",
                    unit="箱",
                    capacity="330ml*24罐",
                    brand="雪碧",
                    is_active=True,
                    is_hot=False,
                    is_new=False,
                    sort_order=2,
                    created_at=datetime.now()
                ),
                Product(
                    name="美汁源果粒橙",
                    description="美汁源果粒橙果汁饮料，含有真实果粒",
                    price=65.0,
                    original_price=75.0,
                    stock=250,
                    category_id=category_map.get("饮料"),
                    image="",
                    unit="箱",
                    capacity="1.25L*12瓶",
                    brand="美汁源",
                    is_active=True,
                    is_hot=False,
                    is_new=True,
                    sort_order=3,
                    created_at=datetime.now()
                ),
                Product(
                    name="台式饮水机",
                    description="台式温热饮水机，适合家庭和办公使用",
                    price=199.0,
                    original_price=299.0,
                    stock=50,
                    category_id=category_map.get("茶具"),
                    image="",
                    unit="台",
                    capacity="",
                    brand="本地品牌",
                    is_active=True,
                    is_hot=False,
                    is_new=True,
                    sort_order=1,
                    created_at=datetime.now()
                ),
                Product(
                    name="立式饮水机",
                    description="立式冷热饮水机，冰温热三用",
                    price=399.0,
                    original_price=599.0,
                    stock=30,
                    category_id=category_map.get("茶具"),
                    image="",
                    unit="台",
                    capacity="",
                    brand="本地品牌",
                    is_active=True,
                    is_hot=False,
                    is_new=False,
                    sort_order=2,
                    created_at=datetime.now()
                )
            ]
            db.add_all(products)
            db.commit()
            print("商品数据创建完成")
        
        if db.query(Store).count() == 0:
            print("正在创建门店数据...")
            stores = [
                Store(
                    name="春城订水旗舰店",
                    address="昆明市五华区人民中路123号",
                    phone="0871-12345678",
                    business_hours="08:00 - 20:00",
                    image="",
                    is_active=True,
                    sort_order=1,
                    created_at=datetime.now()
                ),
                Store(
                    name="春城订水分店（盘龙区）",
                    address="昆明市盘龙区北京路456号",
                    phone="0871-87654321",
                    business_hours="08:00 - 20:00",
                    image="",
                    is_active=True,
                    sort_order=2,
                    created_at=datetime.now()
                ),
                Store(
                    name="春城订水分店（官渡区）",
                    address="昆明市官渡区关上街道789号",
                    phone="0871-11112222",
                    business_hours="08:00 - 20:00",
                    image="",
                    is_active=True,
                    sort_order=3,
                    created_at=datetime.now()
                )
            ]
            db.add_all(stores)
            db.commit()
            print("门店数据创建完成")
        
        if db.query(Address).count() == 0:
            print("正在创建测试地址...")
            test_user = db.query(User).filter(User.username == "testuser").first()
            if test_user:
                addresses = [
                    Address(
                        user_id=test_user.id,
                        name="张三",
                        phone="13800138001",
                        province="云南省",
                        city="昆明市",
                        district="五华区",
                        detail="人民中路123号春城小区1栋101室",
                        is_default=True,
                        created_at=datetime.now()
                    ),
                    Address(
                        user_id=test_user.id,
                        name="李四",
                        phone="13800138002",
                        province="云南省",
                        city="昆明市",
                        district="盘龙区",
                        detail="北京路456号商务大厦A座15层",
                        is_default=False,
                        created_at=datetime.now()
                    )
                ]
                db.add_all(addresses)
                db.commit()
                print("测试地址创建完成")
        
        if db.query(Banner).count() == 0:
            print("正在创建轮播图数据...")
            banners = [
                Banner(
                    title="新用户专享",
                    description="新用户注册即送10元优惠券",
                    image="",
                    link="/products",
                    sort_order=1,
                    is_active=True,
                    created_at=datetime.now()
                ),
                Banner(
                    title="限时促销",
                    description="桶装水满10桶送1桶",
                    image="",
                    link="/products",
                    sort_order=2,
                    is_active=True,
                    created_at=datetime.now()
                ),
                Banner(
                    title="满免运费",
                    description="满50元免配送费",
                    image="",
                    link="/products",
                    sort_order=3,
                    is_active=True,
                    created_at=datetime.now()
                )
            ]
            db.add_all(banners)
            db.commit()
            print("轮播图数据创建完成")
        
        if db.query(Announcement).count() == 0:
            print("正在创建公告数据...")
            announcements = [
                Announcement(
                    title="关于调整配送时间的通知",
                    content="尊敬的用户：为了更好地服务于您，我们将配送时间调整为每日8:00-20:00，如有紧急需求请联系客服。感谢您的支持与理解！",
                    sort_order=1,
                    is_active=True,
                    created_at=datetime.now()
                ),
                Announcement(
                    title="春节放假通知",
                    content="春节期间（2月10日-2月17日）暂停配送服务，2月18日恢复正常配送。请各位用户提前做好饮水准备，预祝大家新年快乐！",
                    sort_order=2,
                    is_active=True,
                    created_at=datetime.now()
                ),
                Announcement(
                    title="新用户注册优惠活动",
                    content="即日起，新用户注册即可获得10元优惠券，首单满30元即可使用。邀请好友注册还可获得额外奖励，快来体验吧！",
                    sort_order=3,
                    is_active=True,
                    created_at=datetime.now()
                )
            ]
            db.add_all(announcements)
            db.commit()
            print("公告数据创建完成")
        
        print("\n" + "="*50)
        print("数据库初始化完成！")
        print("="*50)
        print("\n默认账号信息：")
        print("  管理员账号：admin / 123456")
        print("  测试用户账号：testuser / 123456")
        print("\n商品分类：")
        for c in db.query(Category).all():
            print(f"  - {c.name}")
        print(f"\n商品总数：{db.query(Product).count()}")
        print(f"门店总数：{db.query(Store).count()}")
        print(f"\n配送规则：")
        print("  - 送货上门：满50元免运费，不满50元运费5元")
        print("  - 到店自取：免运费")
        print("\n" + "="*50)
        
    except Exception as e:
        print(f"初始化数据库时出错：{e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_database()
