"""A local TEST store / shipping company to show the whole online flow without accounts on the real platforms (developer
tool — it uses the fake servers in tests/fakes, which are not part of the client updates).

  python manage.py trio_fake_store --platform shopify --port 8001
  python manage.py trio_fake_store --platform bosta --port 8101

Then in the program: «المتاجر المرتبطة» / «شركات الشحن» → connect with the address and keys it prints.
A store makes a new sample order every --orders-every seconds; a shipping company moves each shipment by itself
(picked up → out for delivery → delivered, a step every --step seconds). Ctrl+C stops it.
"""
import random
import time

from django.core.management.base import BaseCommand, CommandError

PLATFORMS = ("shopify", "woo", "easyorders")
CARRIERS = ("bosta", "mylerz", "aramex")
CUSTOMERS = [("منى أحمد", "01012345678", "القاهرة", "الدقي", "12 شارع التحرير، الدقي"), ("سارة محمود", "01112223334", "الجيزة", "الهرم", "5 شارع الهرم، الطالبية"),
             ("ياسمين علي", "01223334445", "الإسكندرية", "سموحة", "20 طريق الحرية، سموحة"), ("كريم سامي", "01556667778", "القاهرة", "مدينة نصر", "8 شارع عباس العقاد")]


class Command(BaseCommand):
    help = "Runs a local fake Shopify / WooCommerce / EasyOrders store or Bosta / Mylerz / Aramex API for testing the online flow"

    def add_arguments(self, parser):
        parser.add_argument("--platform", required=True, choices=PLATFORMS + CARRIERS)
        parser.add_argument("--port", type=int, required=True)
        parser.add_argument("--orders-every", type=int, default=90, help="seconds between sample orders (0 = none)")
        parser.add_argument("--step", type=int, default=20, help="seconds between shipment status steps (shipping companies)")
        parser.add_argument("--trio-items", action="store_true", help="also add the sample clothes (same SKUs as barcodes, 10 pieces each) to THIS program's database")

    def handle(self, platform, port, orders_every, step, trio_items, **kw):
        try:
            from tests import fakes
        except ImportError:
            raise CommandError("tests/fakes is missing — run this from the program's source folder")
        fake = fakes.make(platform, port)
        if platform in CARRIERS:
            fake.auto, fake.step = True, max(5, step)
        if trio_items:
            n = len(fakes.seed_trio())
            self.stdout.write(f"Added / found {n} sample items (sizes × colours) in Trio, shown online.")
        try:
            fake.start()
        except OSError as e:
            raise CommandError(f"Port {port} is busy: {e}")
        url = fake.url
        self.stdout.write(self.style.SUCCESS(f"Fake {platform} running at {url}"))
        self.stdout.write("Type this in Trio:")
        if platform == "shopify":
            self.stdout.write(f"  Online store → Shopify: store address = {url} ; Admin API token = {fake.creds['token']}")
        elif platform == "woo":
            self.stdout.write(f"  Online store → WooCommerce: site address = {url} ; Consumer key = {fake.creds['ck']} ; Consumer secret = {fake.creds['cs']}")
        elif platform == "easyorders":
            self.stdout.write(f"  Online store → EasyOrders: Api-Key = {fake.creds['key']} ; latest order number = 0 ; API address (testing) = {url}")
        elif platform == "bosta":
            self.stdout.write(f"  Shipping → Bosta: API key = {fake.creds['key']} ; API address (testing) = {url}")
        elif platform == "mylerz":
            self.stdout.write(f"  Shipping → Mylerz: user = {fake.creds['user']} ; password = {fake.creds['password']} ; API address (testing) = {url}")
        else:
            c = fake.creds
            self.stdout.write(f"  Shipping → Aramex: UserName = {c['user']} ; Password = {c['password']} ; AccountNumber = {c['account']} ; "
                              f"AccountPin = {c['pin']} ; AccountEntity = {c['entity']} ; AccountCountryCode = {c['country']} ; API address (testing) = {url}")
        self.stdout.write("Sample products (SKU): " + ", ".join(r[2] for _, rows, _ in fakes.SAMPLE for r in rows))
        self.stdout.write("Ctrl+C to stop.")
        skus = [r[2] for _, rows, _ in fakes.SAMPLE for r in rows]
        last = time.time() - (orders_every - 5 if orders_every else 0)
        try:
            while True:
                time.sleep(1)
                if platform in PLATFORMS and orders_every and time.time() - last >= orders_every:
                    last = time.time()
                    name, phone, city, district, addr = random.choice(CUSTOMERS)
                    lines = [(sku, random.randint(1, 2)) for sku in random.sample(skus, random.randint(1, 3))]
                    with fake.lock:
                        o = fake.new_order(lines, pay=random.choice(("cod", "cod", "prepaid")), customer=name, phone=phone, city=city, address=addr)
                    self.stdout.write(f"New order {o.get('name') or o.get('number') or o.get('short_id')}: " + ", ".join(f"{s}×{q}" for s, q in lines))
        except KeyboardInterrupt:
            pass
        finally:
            fake.stop()
