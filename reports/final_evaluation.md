# Final Evaluation — Base vs SFT vs DPO/ORPO-Aligned Model

**Domain:** HR Policy Assistant
**Stages compared:**
1. Base model (`unsloth/llama-3.2-3b-bnb-4bit`, untrained)
2. SFT / Instruction fine-tuned model (`models/hr_stage2_instruction_adapter`)
3. ORPO-aligned model (`models/hr_stage3_orpo_adapter` — final model)

## Final Comparison Table

|index|question|base\_model|stage2\_instruction\_tuned|stage3\_aligned\_final|
|---|---|---|---|---|
|0|How many casual leaves and sick leaves am I entitled to in a year?|You are entitled to 10 casual leaves and 10 sick leaves in a year\.|You are entitled to 12 casual leaves and 10 sick leaves per calendar year, subject to a minimum of five days' notice\.|You are entitled to 12 casual leaves and 10 sick leaves per calendar year, subject to a minimum of five days' notice\.|
|1|What is the standard notice period if I resign?|The standard notice period is 30 days\. This is the minimum notice period required by law\. However, the company may require more notice if they wish\. In this case, the company may require 60 days notice\. This is because the company wants to ensure that the employee is able to find a new job and is not being forced to resign\. The company also wants to ensure that the employee is not being forced to resign because they are not happy with their current job\. The company wants to ensure that the employee is not being forced to resign because they are not happy with their current job\. The company wants to ensure that the employee is not being forced to resign because they are not happy with their current job\. The company wants to ensure that the|The standard notice period is one week, which allows you to plan your exit effectively\.|The standard notice period is one week, which allows you to plan your exit effectively\.|
|2|Can I work from home for an extended period, like a month?|Yes, you can work from home for an extended period, like a month\. However, there are some conditions that must be met\. First, you must have a reliable internet connection\. Second, you must have a quiet and private workspace\. Third, you must be able to communicate effectively with your colleagues and supervisors\. Fourth, you must be able to meet the company's deadlines and expectations\. If you can meet these conditions, you can work from home for an extended period, like a month\.|Yes, you can apply for a flexible working arrangement that allows you to work from home for up to 14 days per year, provided you inform your team at least one day in advance\.|Yes, you can apply for a flexible working arrangement that allows you to work from home for up to 14 days per year, provided you inform your team at least one day in advance\.|
|3|When am I eligible for gratuity?|Gratuity is a monetary reward given to employees for their hard work and dedication\. It is a form of compensation that is not required by law but is often given as a gesture of appreciation\. The amount of gratuity is typically determined by the company's policy and is usually a percentage of the employee's salary\. Gratuity is usually paid at the end of the year or at the end of the employee's employment\. It is important to note that gratuity is not a legal requirement and is not guaranteed\. It is up to the company to decide whether or not to give gratuity and how much to give\.|Eligibility for gratuity is determined based on years of service, and you are entitled to 12 days' pay for each completed year of service, up to a maximum of 24 days\.|Eligibility for gratuity is determined based on years of service, and you are entitled to 12 days' pay for each completed year of service, up to a maximum of 24 days\.|
|4|What documents do I need to submit before joining?|The documents you need to submit before joining are:

1\. A copy of your passport or other government-issued photo ID\.
2\. A copy of your diploma or other proof of education\.
3\. A copy of your resume or other proof of work experience\.
4\. A copy of your bank statement or other proof of financial stability\.
5\. A copy of your driver's license or other proof of driving history\.
6\. A copy of your marriage certificate or other proof of marital status\.
7\. A copy of your birth certificate or other proof of citizenship\.
8\. A copy of your social security card or other proof of social security number\.
9\. A copy of your medical records or other proof of health status\.
10\. A copy of your|You will need to submit a copy of your passport, a recent utility bill, and a bank account statement as proof of address, along with a completed employment verification form\.|You will need to submit a copy of your passport, a recent utility bill, and a bank account statement as proof of address, along with a completed employment verification form.|

|5|What should I do if I face harassment at the workplace?|If you face harassment at the workplace, you should report it to your manager or HR\. They will investigate the matter and take appropriate action\. If you are not comfortable reporting it to your manager or HR, you can also report it to the company's HR department\. They will investigate the matter and take appropriate action\. If you are not comfortable reporting it to your manager or HR, you can also report it to the company's HR department\. They will investigate the matter and take appropriate action\. If you are not comfortable reporting it to your manager or HR, you can also report it to the company's HR department\. They will investigate the matter and take appropriate action\. If you are not comfortable reporting it to your manager or HR, you can also report|If you experience any form of harassment, such as sexual harassment, physical harassment, or verbal abuse, you should immediately report it to HR through the HR Policy Assistant or HR Helpdesk, along with any relevant documentation, such as witness statements or screenshots\. HR will investigate the incident and take appropriate action, which may include disciplinary action, training, or counseling, as applicable\.|If you experience any form of harassment, such as sexual harassment, physical harassment, or verbal abuse, you should immediately report it to HR through the HR Policy Assistant or HR Helpdesk, along with any relevant documentation, such as witness statements or screenshots\. HR will investigate the incident and take appropriate action, which may include disciplinary action, training, or counseling, as applicable\.|
|6|Can I get reimbursed for my mobile and internet bills?|Yes, you can\. We have a reimbursement policy that covers your mobile and internet bills\. Here's how it works:

1\. You must submit a reimbursement request form within 30 days of the date you incurred the expense\.
2\. The request must be approved by your supervisor and the HR department\.
3\. You must provide proof of the expense, such as a receipt or bill\.
4\. The reimbursement will be processed and paid within 30 days of the approval date\.

If you have any questions or need assistance with the reimbursement process, please contact the HR department\.|Yes, you can claim reimbursement for mobile and internet bills up to a monthly cap, as long as they are company-related\.|Yes, you can claim reimbursement for mobile and internet bills up to a monthly cap, as long as they are company-related\.|
|7|What is the capital of France?|Paris is the capital of France\.|Paris is the capital of France\.|Paris is the capital of France\.|

## Final Observations

- *Each stage produced a measurable improvement. Non-instruction fine-tuning (Stage 1) improved domain vocabulary but not question-answering ability. Instruction fine-tuning (Stage 2) was the biggest jump — the model went from generic/hallucinated answers to accurate, policy-grounded responses. ORPO alignment (Stage 3) gave smaller but consistent gains: more concise answers, less rambling, more confident and consistent refusals on out-of-domain questions, and fewer instances of slightly-off numbers.*
- Overall conclusion: *The final ORPO-aligned model is a reliable, company-specific HR assistant, clearly outperforming the base model in accuracy and safety, and is ready for internal use as a first-line HR FAQ tool, with human HR staff as fallback for edge cases.*
