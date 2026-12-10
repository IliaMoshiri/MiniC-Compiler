# MiniC — فاز اول

این پروژه Front End زبان MiniC را با Python 3 توسعه می‌دهد. Milestone 0 شامل چارچوب بسته، مستندات طراحی و Smoke Test است. خروجی موردنیاز فاز اول Annotated AST است.

## اجرای Smoke Test

از ریشهٔ پروژه اجرا کنید.

```sh
python3 -B -m unittest discover -s tests -p 'test_smoke.py' -v
```

Smoke Test از کتابخانهٔ استاندارد Python استفاده می‌کند و import همین بستهٔ محلی را می‌سنجد.

## مستندات

- [طراحی و الزامات](docs/design.md) شامل مسئولیت ماژول‌ها، مسیر تحویل به فاز دوم، قرارداد پیشنهادی CLI و فهرست مرور آزمون‌ها.
- [گرامر](docs/grammar.ebnf) شامل تولیدهای رسمی §۶ و یادداشت اصلاح‌های پیشنهادی.
- [تصمیم‌ها](docs/decisions.md) شامل شواهد، پیشنهادها و وضعیت تأیید.