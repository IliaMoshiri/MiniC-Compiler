# MiniC — فاز اول

Front End زبان MiniC برای درس طراحی کامپایلر، با Python 3. پروژه شامل Lexer دستی، Parser از نوع Recursive Descent، ساخت AST، بازیابی خطاهای نحوی، Symbol Table، Name Resolution و Type Checking است. خروجی موفق، **Annotated AST** و جدول نمادها در قالب JSON است.

**استاد:** دکتر علیدوست نیا  
**اعضای گروه:** ایلیا مشیری، علی شاهمردان و سینا رحیمی

## پیش‌نیاز و اجرا

به Python 3.10 یا جدیدتر نیاز دارید. پروژه از کتابخانهٔ استاندارد Python استفاده می‌کند. فرمان‌ها را از ریشهٔ پروژه، یعنی پوشهٔ حاوی `minic/`، اجرا کنید.

**Windows PowerShell**

```powershell
py -3 -B -m minic ".\examples\recursion.mc"
$LASTEXITCODE
```

**Linux و macOS**

```sh
python3 -B -m minic ./examples/recursion.mc
echo $?
```

CLI یک مسیر فایل متنی UTF-8 می‌گیرد. می‌توانید مسیر را با فایل MiniC خودتان جایگزین کنید.

## خروجی و کد خروج

| Exit Code | نتیجه | خروجی |
| --- | --- | --- |
| `0` | برنامه معتبر است | JSON روی `stdout` با `status: "ok"`، فهرست خالی `diagnostics`، `ast` و `symbols` |
| `1` | برنامه خطای واژگانی، نحوی یا معنایی دارد | JSON روی `stdout` با `status: "error"` و Diagnosticهای نخستین مرحلهٔ ناموفق |
| `2` | آرگومان نامعتبر یا فایل خوانده‌نشدنی است، یا فایل UTF-8 معتبر ندارد | پیام خطا روی `stderr` |

JSON دارای `schema_version: 1` است. هر Diagnostic شامل `phase`، `line`، `column` و `message` است. شمارهٔ خط و ستون از ۱ شروع می‌شود. در خروجی موفق، نوع عبارت‌ها و شناسهٔ نمادهای Resolve‌شده به مصرف‌کنندهٔ AST داده می‌شوند.

## اجرای تست‌ها

**Windows PowerShell**

```powershell
py -3 -B -m unittest discover -s tests -v
py -3 -B tests/run_official_suite.py "C:\path\to\MiniC_Phase1_Complete_Test_Suite.txt"
```

**Linux و macOS**

```sh
python3 -B -m unittest discover -s tests -v
python3 -B tests/run_official_suite.py "/path/to/MiniC_Phase1_Complete_Test_Suite.txt"
```

در فرمان دوم، مسیر نمونه را با مسیر واقعی فایل رسمی آزمون جایگزین کنید. نتیجهٔ ثبت‌شده **۵۴ تست محلی موفق** و **۲۸ مورد رسمی مطابق انتظار** است. از ۲۸ مورد رسمی، ۹ برنامه پذیرفته شدند و ۱ مورد واژگانی، ۵ مورد نحوی و ۱۳ مورد معنایی به‌درستی رد شدند.

## نمونه‌ها

| فایل | کاربرد |
| --- | --- |
| [recursion.mc](examples/recursion.mc) | تعریف تابع، Self-Recursion و فراخوانی تابع |
| [arrays_and_scopes.mc](examples/arrays_and_scopes.mc) | مقداردهی آرایه، حلقه و Shadowing |
| [lexical_error.mc](examples/lexical_error.mc) | گزارش کاراکتر نامعتبر |
| [syntax_recovery.mc](examples/syntax_recovery.mc) | گزارش دو خطای نحوی در یک اجرا |
| [semantic_errors.mc](examples/semantic_errors.mc) | گزارش تغییر `final` و ناسازگاری نوع آرگومان |

## ساختار پروژه و مستندات

- `minic/` شامل پیاده‌سازی Compiler و نقطهٔ ورود CLI است.
- `tests/` شامل تست‌های محلی و Runner مجموعهٔ رسمی است.
- `examples/` شامل پنج برنامهٔ نمونه برای بررسی و ارائه است.
- [طراحی و الزامات](docs/design.md) معماری، مرز ماژول‌ها و قرارداد طراحی CLI را توضیح می‌دهد.
- [گرامر نهایی](docs/grammar.ebnf) نحو پیاده‌شده و تصمیم‌های خاص Parser را ثبت می‌کند.
- [FIRST، FOLLOW و Parsing Table](docs/parsing-table.md) مجموعه‌ها، تولیدهای شماره‌دار و تصمیم اتصال `else` را توضیح می‌دهد.
- [ثبت تصمیم‌های طراحی](docs/decisions.md) شواهد و گزینه‌های بررسی‌شده در روند توسعه را نگه می‌دارد.

تمرکز فاز اول بر تحلیل و تولید Annotated AST است. اجرای برنامه، تولید کد میانی و تحلیل مسیرهای کنترل خارج از محدودهٔ این فازند.