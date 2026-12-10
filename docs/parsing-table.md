# FIRST، FOLLOW و Parsing Table

این جدول بر پایهٔ `grammar.ebnf` و پس از تبدیل Optional و Repetition به تولیدهای BNF محاسبه شده است. `EOF` توکن پایان ورودی است و `$` نشانگر انتهای تحلیل روی کاغذ. `ε` در FIRST می‌آید و در FOLLOW یا ستون‌های جدول قرار نمی‌گیرد.

## روش محاسبه

مجموعه‌ها تا رسیدن به Fixed Point به‌روز می‌شوند. FIRST یک رشته از چپ پیمایش می‌شود. فقط وقتی نماد فعلی Nullable است، نماد بعدی بررسی می‌شود. برای هر حضور `B` در تولید `A → α B β`، اعضای FIRST(β) به‌جز `ε` به FOLLOW(B) اضافه می‌شوند. اگر `β` تهی‌پذیر باشد، FOLLOW(A) نیز منتقل می‌شود.

## FIRST و FOLLOW

| Nonterminal | FIRST | FOLLOW |
| --- | --- | --- |
| `Program` | `EOF bool final int void` | `$` |
| `Globals` | `bool final int void ε` | `EOF` |
| `GlobalDecl` | `bool final int void` | `EOF bool final int void` |
| `GlobalTail` | `( ; = [` | `EOF bool final int void` |
| `ValueType` | `bool int` | `IDENT` |
| `FunctionTail` | `(` | `EOF bool final int void` |
| `ParamsOpt` | `bool int ε` | `)` |
| `ParamList` | `bool int` | `)` |
| `ParamsTail` | `, ε` | `)` |
| `Param` | `bool int` | `) ,` |
| `VarCore` | `bool int` | `;` |
| `VarTail` | `= [ ε` | `;` |
| `ArrayInitOpt` | `= ε` | `;` |
| `ScalarInitOpt` | `= ε` | `;` |
| `ArrayInitializer` | `{` | `;` |
| `ConstDecl` | `final` | `( - EOF IDENT INT_LIT bool break continue else false final for if int not print return true void while { }` |
| `Block` | `{` | `( - EOF IDENT INT_LIT bool break continue else false final for if int not print return true void while { }` |
| `Statements` | `( - IDENT INT_LIT bool break continue false final for if int not print return true while { ε` | `}` |
| `Statement` | `( - IDENT INT_LIT bool break continue false final for if int not print return true while {` | `( - IDENT INT_LIT bool break continue else false final for if int not print return true while { }` |
| `ExprStmtTail` | `= ε` | `;` |
| `IfStmt` | `if` | `( - IDENT INT_LIT bool break continue else false final for if int not print return true while { }` |
| `ElseOpt` | `else ε` | `( - IDENT INT_LIT bool break continue else false final for if int not print return true while { }` |
| `WhileStmt` | `while` | `( - IDENT INT_LIT bool break continue else false final for if int not print return true while { }` |
| `ForStmt` | `for` | `( - IDENT INT_LIT bool break continue else false final for if int not print return true while { }` |
| `ForInitOpt` | `IDENT bool int ε` | `;` |
| `ForInit` | `IDENT bool int` | `;` |
| `ForPostOpt` | `IDENT ε` | `)` |
| `ForPost` | `IDENT` | `)` |
| `ForPostTail` | `++ -- =` | `)` |
| `LValue` | `IDENT` | `++ -- =` |
| `IndexOpt` | `[ ε` | `++ -- =` |
| `ExprOpt` | `( - IDENT INT_LIT false not true ε` | `;` |
| `Expr` | `( - IDENT INT_LIT false not true` | `) , ; = ] }` |
| `OrExpr` | `( - IDENT INT_LIT false not true` | `) , ; = ] }` |
| `OrTail` | `or ε` | `) , ; = ] }` |
| `AndExpr` | `( - IDENT INT_LIT false not true` | `) , ; = ] or }` |
| `AndTail` | `and ε` | `) , ; = ] or }` |
| `EqExpr` | `( - IDENT INT_LIT false not true` | `) , ; = ] and or }` |
| `EqTail` | `!= == ε` | `) , ; = ] and or }` |
| `RelExpr` | `( - IDENT INT_LIT false not true` | `!= ) , ; = == ] and or }` |
| `RelTail` | `< <= > >= ε` | `!= ) , ; = == ] and or }` |
| `AddExpr` | `( - IDENT INT_LIT false not true` | `!= ) , ; < <= = == > >= ] and or }` |
| `AddTail` | `+ - ε` | `!= ) , ; < <= = == > >= ] and or }` |
| `MulExpr` | `( - IDENT INT_LIT false not true` | `!= ) + , - ; < <= = == > >= ] and or }` |
| `MulTail` | `% * / ε` | `!= ) + , - ; < <= = == > >= ] and or }` |
| `UnaryExpr` | `( - IDENT INT_LIT false not true` | `!= % ) * + , - / ; < <= = == > >= ] and or }` |
| `PostfixExpr` | `( IDENT INT_LIT false true` | `!= % ) * + , - / ; < <= = == > >= ] and or }` |
| `PostfixTail` | `++ -- ε` | `!= % ) * + , - / ; < <= = == > >= ] and or }` |
| `Primary` | `( IDENT INT_LIT false true` | `!= % ) * + ++ , - -- / ; < <= = == > >= ] and or }` |
| `PrimaryTail` | `( [ ε` | `!= % ) * + ++ , - -- / ; < <= = == > >= ] and or }` |
| `ArgsOpt` | `( - IDENT INT_LIT false not true ε` | `)` |
| `ArgList` | `( - IDENT INT_LIT false not true` | `)` |
| `ExprListTail` | `, ε` | `) }` |

## تولیدهای شماره‌دار و جدول پراکنده

هر سطر یک تولید و Lookaheadهای انتخاب آن را در کروشهٔ انتهایی نشان می‌دهد. برای تولید تهی‌پذیر، Lookup از FOLLOW سمت چپ نیز استفاده می‌کند. خانه‌های نشان‌داده‌نشده خطای نحوی‌اند.

```text
 01  Program           →  Globals EOF                                          [EOF bool final int void]
 02  Globals           →  GlobalDecl Globals                                   [bool final int void]
 03  Globals           →  ε                                                    [EOF]
 04  GlobalDecl        →  ConstDecl                                            [final]
 05  GlobalDecl        →  ValueType IDENT GlobalTail                           [bool int]
 06  GlobalDecl        →  void IDENT FunctionTail                              [void]
 07  GlobalTail        →  FunctionTail                                         [(]
 08  GlobalTail        →  VarTail ;                                            [; = []
 09  ValueType         →  int                                                  [int]
 10  ValueType         →  bool                                                 [bool]
 11  FunctionTail      →  ( ParamsOpt ) Block                                  [(]
 12  ParamsOpt         →  ParamList                                            [bool int]
 13  ParamsOpt         →  ε                                                    [)]
 14  ParamList         →  Param ParamsTail                                     [bool int]
 15  ParamsTail        →  , Param ParamsTail                                   [,]
 16  ParamsTail        →  ε                                                    [)]
 17  Param             →  ValueType IDENT                                      [bool int]
 18  VarCore           →  ValueType IDENT VarTail                              [bool int]
 19  VarTail           →  [ INT_LIT ] ArrayInitOpt                             [[]
 20  VarTail           →  ScalarInitOpt                                        [; =]
 21  ArrayInitOpt      →  = ArrayInitializer                                   [=]
 22  ArrayInitOpt      →  ε                                                    [;]
 23  ScalarInitOpt     →  = Expr                                               [=]
 24  ScalarInitOpt     →  ε                                                    [;]
 25  ArrayInitializer  →  { Expr ExprListTail }                                [{]
 26  ConstDecl         →  final ValueType IDENT = Expr ;                       [final]
 27  Block             →  { Statements }                                       [{]
 28  Statements        →  Statement Statements                                 [( - IDENT INT_LIT bool break continue false final for if int not print return true while {]
 29  Statements        →  ε                                                    [}]
 30  Statement         →  VarCore ;                                            [bool int]
 31  Statement         →  ConstDecl                                            [final]
 32  Statement         →  Block                                                [{]
 33  Statement         →  IfStmt                                               [if]
 34  Statement         →  WhileStmt                                            [while]
 35  Statement         →  ForStmt                                              [for]
 36  Statement         →  return ExprOpt ;                                     [return]
 37  Statement         →  print Expr ;                                         [print]
 38  Statement         →  break ;                                              [break]
 39  Statement         →  continue ;                                           [continue]
 40  Statement         →  Expr ExprStmtTail ;                                  [( - IDENT INT_LIT false not true]
 41  ExprStmtTail      →  = Expr                                               [=]
 42  ExprStmtTail      →  ε                                                    [;]
 43  IfStmt            →  if ( Expr ) Statement ElseOpt                        [if]
 44  ElseOpt           →  else Statement                                       [else]
 45  ElseOpt           →  ε                                                    [( - IDENT INT_LIT bool break continue else false final for if int not print return true while { }]
 46  WhileStmt         →  while ( Expr ) Statement                             [while]
 47  ForStmt           →  for ( ForInitOpt ; ExprOpt ; ForPostOpt ) Statement  [for]
 48  ForInitOpt        →  ForInit                                              [IDENT bool int]
 49  ForInitOpt        →  ε                                                    [;]
 50  ForInit           →  VarCore                                              [bool int]
 51  ForInit           →  LValue = Expr                                        [IDENT]
 52  ForPostOpt        →  ForPost                                              [IDENT]
 53  ForPostOpt        →  ε                                                    [)]
 54  ForPost           →  LValue ForPostTail                                   [IDENT]
 55  ForPostTail       →  ++                                                   [++]
 56  ForPostTail       →  --                                                   [--]
 57  ForPostTail       →  = Expr                                               [=]
 58  LValue            →  IDENT IndexOpt                                       [IDENT]
 59  IndexOpt          →  [ Expr ]                                             [[]
 60  IndexOpt          →  ε                                                    [++ -- =]
 61  ExprOpt           →  Expr                                                 [( - IDENT INT_LIT false not true]
 62  ExprOpt           →  ε                                                    [;]
 63  Expr              →  OrExpr                                               [( - IDENT INT_LIT false not true]
 64  OrExpr            →  AndExpr OrTail                                       [( - IDENT INT_LIT false not true]
 65  OrTail            →  or AndExpr OrTail                                    [or]
 66  OrTail            →  ε                                                    [) , ; = ] }]
 67  AndExpr           →  EqExpr AndTail                                       [( - IDENT INT_LIT false not true]
 68  AndTail           →  and EqExpr AndTail                                   [and]
 69  AndTail           →  ε                                                    [) , ; = ] or }]
 70  EqExpr            →  RelExpr EqTail                                       [( - IDENT INT_LIT false not true]
 71  EqTail            →  == RelExpr EqTail                                    [==]
 72  EqTail            →  != RelExpr EqTail                                    [!=]
 73  EqTail            →  ε                                                    [) , ; = ] and or }]
 74  RelExpr           →  AddExpr RelTail                                      [( - IDENT INT_LIT false not true]
 75  RelTail           →  < AddExpr RelTail                                    [<]
 76  RelTail           →  <= AddExpr RelTail                                   [<=]
 77  RelTail           →  > AddExpr RelTail                                    [>]
 78  RelTail           →  >= AddExpr RelTail                                   [>=]
 79  RelTail           →  ε                                                    [!= ) , ; = == ] and or }]
 80  AddExpr           →  MulExpr AddTail                                      [( - IDENT INT_LIT false not true]
 81  AddTail           →  + MulExpr AddTail                                    [+]
 82  AddTail           →  - MulExpr AddTail                                    [-]
 83  AddTail           →  ε                                                    [!= ) , ; < <= = == > >= ] and or }]
 84  MulExpr           →  UnaryExpr MulTail                                    [( - IDENT INT_LIT false not true]
 85  MulTail           →  * UnaryExpr MulTail                                  [*]
 86  MulTail           →  / UnaryExpr MulTail                                  [/]
 87  MulTail           →  % UnaryExpr MulTail                                  [%]
 88  MulTail           →  ε                                                    [!= ) + , - ; < <= = == > >= ] and or }]
 89  UnaryExpr         →  not UnaryExpr                                        [not]
 90  UnaryExpr         →  - UnaryExpr                                          [-]
 91  UnaryExpr         →  PostfixExpr                                          [( IDENT INT_LIT false true]
 92  PostfixExpr       →  Primary PostfixTail                                  [( IDENT INT_LIT false true]
 93  PostfixTail       →  ++ PostfixTail                                       [++]
 94  PostfixTail       →  -- PostfixTail                                       [--]
 95  PostfixTail       →  ε                                                    [!= % ) * + , - / ; < <= = == > >= ] and or }]
 96  Primary           →  INT_LIT                                              [INT_LIT]
 97  Primary           →  true                                                 [true]
 98  Primary           →  false                                                [false]
 99  Primary           →  ( Expr )                                             [(]
100  Primary           →  IDENT PrimaryTail                                    [IDENT]
101  PrimaryTail       →  ( ArgsOpt )                                          [(]
102  PrimaryTail       →  [ Expr ]                                             [[]
103  PrimaryTail       →  ε                                                    [!= % ) * + ++ , - -- / ; < <= = == > >= ] and or }]
104  ArgsOpt           →  ArgList                                              [( - IDENT INT_LIT false not true]
105  ArgsOpt           →  ε                                                    [)]
106  ArgList           →  Expr ExprListTail                                    [( - IDENT INT_LIT false not true]
107  ExprListTail      →  , Expr ExprListTail                                  [,]
108  ExprListTail      →  ε                                                    [) }]
```

## تصمیم‌های Parser

- تنها خانهٔ چندتولیدی در این جدول `[ElseOpt, else]` است. تولیدهای ۴۴ و ۴۵ در این خانه قرار می‌گیرند. Parser در حضور `else` شاخهٔ صریح را انتخاب می‌کند. هنگام بازگشت از فراخوانی بازگشتی، نزدیک‌ترین `if` باز آن را مصرف کرده است.
- برای `int x;` و `int f() {}`، پیشوند نوع و شناسه مشترک است. توکن `(` بعد از نام مسیر تابع را انتخاب می‌کند. `[`, `=` و `;` مسیر اعلان متغیر را انتخاب می‌کنند.
- در Primary، پس از `IDENT`، توکن `(` مسیر Call و `[` مسیر Array Access را انتخاب می‌کند. دیگر Lookaheadهای مجاز، Primary بدون پسوند می‌دهند.
- در `ExprStmtTail`، توکن `=` از نظر جدول شاخهٔ Assignment را انتخاب می‌کند. Parser شکل سمت چپ را نیز بررسی می‌کند. `a[i] = x;` پذیرفته و `a + b = x;` در Syntax رد می‌شود. این شرط ساختاری پس از خواندن Expr سمت چپ اعمال می‌شود.
- جدول شکل مجاز LValue را در هدر `for` نشان می‌دهد. پیاده‌سازی با خواندن پیشوند مشترک Expr و بررسی شکل AST تصمیم معادل می‌گیرد. در `for (;;)`، نخستین `;` برای Init خالی، دومین `;` برای شرط خالی و `)` برای Post خالی انتخاب می‌شوند.
- گرامر سطح‌های Expression بازگشت چپ ندارد. تکرار هر سطح به Tail تبدیل شده است. Parser آن تکرار را با حلقه اجرا می‌کند و AST عبارت `a - b - c` را به شکل `(a - b) - c` می‌سازد. در `a + b * c`، سطح ضرب پیش از ساخت گرهٔ جمع کامل می‌شود.
- این گرامر یک تعارض LL(1) در `ElseOpt` دارد. Parsing Table و شرط شکل AST ابزار مستندسازی‌اند. Recursive Descent همان انتخاب‌ها را در کد انجام می‌دهد. در CLI، پذیرش موفق مستلزم پایان ورودی و نبود Diagnostic بازیابی است.