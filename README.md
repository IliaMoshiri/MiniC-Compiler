# MiniC — فاز اول

این پروژه Front End زبان MiniC را با Python 3 توسعه می‌دهد. Milestone 0 شامل ساختار اولیهٔ بسته، مستندات طراحی و یک Smoke Test برای بررسی import است. خروجی موردنیاز فاز اول یک درخت نحو انتزاعی حاشیه‌نویسی‌شده (Annotated AST) است.

## اجرای Smoke Test

در Windows، دستور زیر را از ریشهٔ پروژه در PowerShell یا ترمینال VS Code اجرا کنید.

```powershell
py -3 -B -m unittest discover -s tests -p "test_smoke.py" -v
```

در macOS یا Linux، از دستور زیر استفاده کنید.

```sh
python3 -B -m unittest discover -s tests -p 'test_smoke.py' -v
```

این تست از کتابخانهٔ استاندارد Python استفاده می‌کند و بررسی می‌کند که `import minic` بستهٔ همین پروژه را بارگذاری کند. نتیجهٔ مورد انتظار `Ran 1 test` و `OK` است.

## مستندات

- [طراحی و الزامات](docs/design.md) شامل مسئولیت ماژول‌ها، داده‌های لازم برای فاز دوم، قرارداد پیشنهادی CLI و مرور ۲۸ آزمون رسمی است.
- [گرامر](docs/grammar.ebnf) شامل تولیدهای رسمی بخش ۶ و توضیح اصلاح‌های پیشنهادی است.
- [تصمیم‌های طراحی](docs/decisions.md) شامل شواهد، تفسیرهای پیشنهادی و وضعیت تأیید تصمیم‌هاست.