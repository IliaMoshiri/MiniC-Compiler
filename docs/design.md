# طراحی Front End فاز اول

## منابع و اولویت

سند «Phase 1.pdf» مرجع الزام‌هاست. «MiniC_Phase1_Complete_Test_Suite.txt» رفتار قابل مشاهده و موارد ناسازگار با گرامر چاپ‌شده را روشن می‌کند. «compiler-midterm-review-fa.pdf» مرجع روش‌های Scanner، Recursive Descent و مستندسازی Parsing است. وضعیت موارد اختلاف در [decisions.md](decisions.md) ثبت شده است.

## الزامات تحویل فاز اول

| منبع | الزام |
|---|---|
| §§۱–۴ و ۱۶ | Front End ماژولار و Annotated AST دارای اطلاعات نوع و نماد برای فاز دوم. ثبت تصمیم‌ها، الگوریتم‌ها و مثال هر قاعده با نگارش یکدست. تولید کد میانی، Optimization و Control-Flow Analysis در فاز بعد بررسی می‌شوند. |
| §§۵–۶ | انواع `int` و `bool` و آرایهٔ یک‌بعدی از آن‌ها، `void` فقط در نوع بازگشتی، اعلان سراسری و محلی، `final`، دسترسی آرایه، توابع، فراخوانی و Self-Recursion، انتساب و عبارت‌های حسابی و منطقی و رابطه‌ای، کنترل جریان و `print`. فهرست Keywords در §۵.۲ مرجع است. تولیدهای متناظر با `break` و `continue` به تصمیم G3 نیاز دارند. |
| §§۷–۸ | Tokenهای Identifier، IntLit، Keyword، Operator و Delimiter، مدیریت Comment تک‌خطی و چندخطی و Whitespace، خطای کاراکتر نامعتبر، ساخت AST و مستندسازی الگوهای Lexer، BNF/EBNF، FIRST/FOLLOW، Parsing Table و برخورد با Left Recursion. |
| §§۹–۱۰ | AST ساختار واقعی منبع را حفظ کند. Diagnosticهای Lexical و Syntax شامل خط، ستون، دسته و توضیح کوتاه باشند. |
| §§۱۱–۱۳ | Nested Scope، Shadowing، منع Redeclaration، تشخیص نام تعریف‌نشده و Use Before Declaration، اطلاعات نوع و Scope و Entity و Initializer و اندازهٔ آرایه. Type Checking برای عملگرها، انتساب و مقداردهی، شرط و حلقه، اندیس و دسترسی آرایه، `final`، تعداد و نوع آرگومان‌ها و `return`. تبدیل ضمنی `int` و `bool` در مثال‌های سند پذیرفته نمی‌شود. |
| §§۱۴–۱۵ | کد تمیز و ماژولار، مستندات Front End و Parsing Table، گزارش و ارائهٔ کوتاه، حداقل پنج برنامهٔ نمونه با پوشش موارد درست، خطاهای نحوی و معنایی، آرایه، تابع و Recursion. پوشش خطای Lexical و ارزیابی با مجموعه‌های آشکار و پنهان نیز در §۱۵ آمده است. |

## انتخاب‌های پیاده‌سازی

Python 3 انتخاب قطعی کاربر است. Lexer دستی و Recursive Descent دستی با §§۷–۸ سازگارند. Parser Generator در طرح کاربر جایی ندارد و کتابخانهٔ استاندارد برای ساختار فعلی کافی است. سند Lexer دستی یا Flex را مجاز می‌داند و Recovery از نوع Panic Mode یا Synchronization را توصیه می‌کند. Scope Stack روش پیشنهادی سند برای تحقق Nested Scope است. `String` اختیاری است و Aliasهای منطقی فقط در صورت انتخاب و مستندسازی در Lexer قابل افزودن‌اند. CLI و قالب تبادل داده در سند الزام نشده‌اند.

## مرز ماژول‌ها و تحویل به فاز دوم

جریان داده: Source Text → Tokens → AST → Annotated AST و Symbol Records.

| ماژول آینده | مسئولیت و مرز داده |
|---|---|
| `tokens.py` | دسته و Lexeme توکن، موقعیت منبع و EOF. |
| `diagnostics.py` | دادهٔ مشترک Diagnostic شامل فاز، موقعیت و پیام. هر مرحله نتیجه و Diagnosticهای خود را به Driver برمی‌گرداند. |
| `lexer.py` | متن منبع را به توالی Tokenها و خطاهای Lexical تبدیل می‌کند. Maximal Munch با Cursor و اولویت Keyword پس از خواندن کامل Identifier. |
| `parser.py` | Tokenها را به AST ساختاری و خطاهای Syntax تبدیل می‌کند. سطح‌های تقدم جدا و تصمیم Lookahead مستند. Recovery در مرز Statement با تضمین پیشرفت پیشنهاد می‌شود. |
| `ast_nodes.py` | ساختار مستقل AST و Source Span. گره‌های اصلی شامل Program، Declarationها، Block، Statementها و Expressionهای §۹ هستند. ترتیب منبع، شاخه‌های If، بدنهٔ حلقه و اجزای جداگانهٔ For حفظ می‌شوند. گره‌های وابسته به تصمیم باز پس از تأیید اضافه می‌شوند. |
| `symbols.py` | Scope Stack و رکوردهای Symbol. Lookup فعال فقط Scopeهای باز را می‌بیند. رکوردهای Scope بسته برای اتصال AST باقی می‌مانند. |
| `semantic.py` | پیمایش AST و Name Resolution، Type Checking و Annotation. نتیجهٔ موفق حاوی AST و رکوردهای Symbol است. |
| `__main__.py` | Driver پیشنهادی برای خواندن فایل، اجرای فازها، چاپ نتیجه و Exit Code. |

فاز دوم باید بتواند درخت موفق و رکوردهای Symbol را از رابط داخلی دریافت کند. اطلاعات لازم شامل نوع هر Expr، اتصال Declaration و هر استفادهٔ نام به Symbol، امضای تابع، نوع عنصر و اندازهٔ آرایه، وضعیت تغییرپذیری، محل اعلان و Scope است. شناسهٔ Symbol در هر واحد ترجمه یکتا خواهد بود تا Shadowing در مصرف بعدی حفظ شود. این مدل پیشنهادی، قرارداد نمایش CLI را از مدل دادهٔ داخلی جدا نگه می‌دارد.

## CLI پیشنهادی، در انتظار تأیید C1

- اجرا از ریشه با `python -m minic <source-path>`. یک فایل UTF-8، بدون نیاز به پسوند اجباری. `.mc` نام‌گذاری نمونه‌هاست.
- موفقیت با Exit Code 0 و یک JSON روی stdout شامل `schema_version: 1`، `status: "ok"`، `diagnostics: []`، `ast` و `symbols`.
- خطای برنامه با Exit Code 1 و JSON شامل `schema_version: 1`، `status: "error"` و فهرست غیرخالی `diagnostics`. در این حالت کلیدهای `ast` و `symbols` غایب‌اند. در هر دو حالت stdout با خط جدید پایان می‌یابد و stderr خالی است.
- خطای آرگومان، خواندن فایل یا UTF-8 نامعتبر با Exit Code 2 و پیام کوتاه روی stderr. stdout خالی است.
- هر Diagnostic شامل `phase`، `line`، `column` و `message` است. ترتیب بر اساس مکان در منبع و در محل برابر به ترتیب تولید است. شروع خط و ستون از ۱ است. Lexer کل ورودی را می‌بیند و عبور به فاز بعد پس از موفقیت فاز قبلی انجام می‌شود.
- گرهٔ JSON شامل `kind` و `span` با شروع شامل و پایان غیرشامل است. Expressionها `type` و نام‌های Resolve‌شده `symbol_id` دارند. رکورد Symbol شامل نام، نوع موجودیت، نوع، Scope، محل اعلان و اطلاعات مربوط به آرایه، تابع یا Initializer است. ترتیب Declaration و Symbol از منبع می‌آید.

سند رسمی خروجی Annotated AST و گزارش مکان خطا را الزام می‌کند. فرمان، JSON، Exit Codeها، جزئیات Span، ترتیب Diagnostics و توقف بین فازها انتخاب طراحی‌اند. قالب متنی Suite نمونهٔ نمایش انسانی است.

## برنامهٔ مستندسازی Parser

پس از تأیید، گرامر مرجع به BNF شماره‌دار برای تحلیل تبدیل می‌شود. Nullable، FIRST و FOLLOW تا Fixed Point محاسبه و FIRST⁺ هر تولید ثبت می‌شود. طبق جزوه، `ε` در نمایش FIRST⁺ می‌تواند بماند و ستون جدول ندارد. جدول برای هر Nonterminal/Lookahead تولید یا خطا را مشخص می‌کند. تعارض `else` و تصمیم Assignment/ExprStmt کنار جدول با Trace توضیح داده می‌شوند. گرامر فعلی به‌عنوان LL(1) بی‌تعارض معرفی نمی‌شود.

## ثبت مرور ۲۸ آزمون رسمی

جدول فقط انتظارهای مرورشده را ثبت می‌کند. ورودی‌ها و متن خروجی نمونه در پیوست اصلی هستند. این موارد در Milestone 0 اجرا نمی‌شوند.

| آزمون | انتظار | رفتار مورد بررسی |
|---|---|---|
| ۱ | معتبر | اعلان Scalar و تقدم ضرب |
| ۲ | معتبر | Boolean، تقدم not و if/else |
| ۳ | معتبر | فهرست اولیهٔ آرایه، خواندن و نوشتن عنصر |
| ۴ | معتبر | تابع، پارامتر و Self-Recursion |
| ۵ | معتبر | Shadowing و بازیابی نام بیرونی |
| ۶ | معتبر | while، for، Postfix و Scope حلقه |
| ۷ | معتبر در Suite | final، break و continue. تعارض G3 |
| ۸ | Syntax | نبود نقطه‌ویرگول |
| ۹ | Syntax | نبود پرانتز بستهٔ شرط |
| ۱۰ | Syntax | عملوند نامعتبر بعد از جمع |
| ۱۱ | Syntax | نبود پرانتز بستهٔ پارامترها |
| ۱۲ | Lexical | کاراکتر نامعتبر @ |
| ۱۳ | Lexical یا Syntax | 123abc و سیاست مستند L2 |
| ۱۴ | معتبر | حذف Commentها همراه با حفظ موقعیت |
| ۱۵ | Semantic | مقدار int برای bool |
| ۱۶ | Semantic | نام تعریف‌نشده |
| ۱۷ | Semantic | Redeclaration در همان Scope |
| ۱۸ | Semantic | انتساب مجدد به final |
| ۱۹ | Semantic | نوع آرگومان دوم نامعتبر |
| ۲۰ | Semantic | نوع Return نامعتبر |
| ۲۱ | Semantic | شرط if با int |
| ۲۲ | Semantic | اندیس آرایه با bool |
| ۲۳ | Semantic | بازگشت مقدار از تابع void |
| ۲۴ | معتبر | Shadowing میان دو نوع و print هر دو |
| ۲۵ | Semantic | Use Before Declaration |
| ۲۶ | Semantic | تعداد آرگومان نامعتبر |
| ۲۷ | Semantic | ضرب bool در int |
| ۲۸ | Semantic | نتیجهٔ void در Initializer |