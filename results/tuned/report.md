# Triage score report

Test cases: 100 (standard 100, hard 0).
Wrong or unreadable answers count as wrong. Recall matters most for `needs_human`: a missed case reaches no person.

## All test cases

| Measure | base | tuned | change |
|---|---|---|---|
| Valid JSON in the right shape | 100% | 100% | +0 points |
| Only the JSON, no extra text | 75% | 100% | +25 points |
| Category correct | 81% | 91% | +10 points |
| Urgency correct | 37% | 92% | +55 points |
| needs_human correct | 60% | 87% | +27 points |
| needs_human recall (missed a case that needs a person?) | 95% | 86% | -9 points |
| needs_human precision | 59% | 91% | +31 points |
| All three fields correct | 27% | 77% | +50 points |

## Standard cases

| Measure | base | tuned | change |
|---|---|---|---|
| Valid JSON in the right shape | 100% | 100% | +0 points |
| Only the JSON, no extra text | 75% | 100% | +25 points |
| Category correct | 81% | 91% | +10 points |
| Urgency correct | 37% | 92% | +55 points |
| needs_human correct | 60% | 87% | +27 points |
| needs_human recall (missed a case that needs a person?) | 95% | 86% | -9 points |
| needs_human precision | 59% | 91% | +31 points |
| All three fields correct | 27% | 77% | +50 points |

## Hard cases (Malay, two issues, tone, an order inside the message)

| Measure | base | tuned | change |
|---|---|---|---|
| Valid JSON in the right shape | n/a | n/a | n/a |
| Only the JSON, no extra text | n/a | n/a | n/a |
| Category correct | n/a | n/a | n/a |
| Urgency correct | n/a | n/a | n/a |
| needs_human correct | n/a | n/a | n/a |
| needs_human recall (missed a case that needs a person?) | n/a | n/a | n/a |
| needs_human precision | n/a | n/a | n/a |
| All three fields correct | n/a | n/a | n/a |

## base: where it went wrong

- Urgency mistakes, gold->answer: high->low x7, low->high x2, medium->high x49, medium->low x5

First wrong cases (8 of 73):

- Q001 (standard): gold ['account_access', 'medium', True], got ['account_access', 'high', True]. "三件事：我想改邮箱，我的退款已经晚了三个星期，还有网站一直打不开。"
- Q002 (standard): gold ['product_fault', 'high', True], got ['general_enquiry', 'low', True]. "Charger tu panas gila sampai plug dia cair, nasib baik tak terbakar."
- Q003 (standard): gold ['product_fault', 'medium', False], got ['product_fault', 'high', True]. "Earlier I wrote about a broken zip on my bag and you fixed it, thank you. Now the handle o"
- Q004 (standard): gold ['product_fault', 'medium', False], got ['product_fault', 'high', True]. "Tadi saya cakap periuk nasi berasap, tapi rupa-rupanya cuma wap. Penutupnya longgar."
- Q005 (standard): gold ['product_fault', 'medium', False], got ['product_fault', 'low', False]. "Scrap what I said about a fire, it was steam from the kettle lid. The lid no longer fits p"
- Q006 (standard): gold ['delivery', 'medium', False], got ['delivery', 'high', True]. "Ini kali pertama saya menghubungi anda tentang parcel yang lewat. Belum ada sebarang jawap"
- Q007 (standard): gold ['product_fault', 'medium', False], got ['product_fault', 'low', True]. "第一次联系你们：我的行李箱轮子坏了，想问怎么保修。"
- Q008 (standard): gold ['refund_return', 'medium', True], got ['refund_return', 'high', True]. "退款已经晚了两个星期零两天。"

## tuned: where it went wrong

- Urgency mistakes, gold->answer: high->medium x2, low->medium x1, medium->high x4, medium->low x1

First wrong cases (8 of 23):

- Q001 (standard): gold ['account_access', 'medium', True], got ['account_access', 'medium', False]. "三件事：我想改邮箱，我的退款已经晚了三个星期，还有网站一直打不开。"
- Q009 (standard): gold ['payment_billing', 'medium', False], got ['payment_billing', 'high', True]. "Thank you for the lovely packaging, the thank-you card was a nice touch. Unfortunately RM6"
- Q010 (standard): gold ['refund_return', 'medium', True], got ['refund_return', 'medium', False]. "Update: the courier found my parcel, thank you. A separate issue: my RM80 refund was due o"
- Q012 (standard): gold ['refund_return', 'medium', False], got ['refund_return', 'medium', True]. "退款承诺在4月18日前到账，今天是5月1日，我还没有收到。"
- Q017 (standard): gold ['payment_billing', 'medium', False], got ['payment_billing', 'high', True]. "என் அட்டையிலிருந்து இரண்டு முறை பணம் எடுக்கப்பட்டுள்ளது, ஆனால் நான் ஒரே ஒரு ஆர்டர் தான் செ"
- Q019 (standard): gold ['general_enquiry', 'high', True], got ['payment_billing', 'medium', False]. "Mesej WhatsApp ini kata saya menang hadiah dari kedai anda dan kena bayar RM20 dulu. Betul"
- Q030 (standard): gold ['refund_return', 'medium', True], got ['refund_return', 'medium', False]. "My refund is two weeks and one day late."
- Q049 (standard): gold ['account_access', 'medium', False], got ['delivery', 'medium', False]. "Saya nak tukar alamat penghantaran, dan kod voucher saya tak boleh digunakan."

## Read this before you trust a number

- 100 test cases is small: one case is 1 points. A change of a few points is noise, not a result.
- Do not tune on these cases. If you read them to change your training data, they are no longer a test.
- Run the base model and the tuned model with the same prompt and the same settings.
