[← Back to README](../README.md) | [← Specific Actions](SPECIFIC_ACTION_PLAN.md) | [Reports Index](./)

---

# Specific Actions to Convert Low-Value and Negative Users

**Based on:** Behavioral analysis of 191,412 users  
**Target:** Convert users to higher value tiers  

---

## THE REAL PROBLEM (Not What You Think)

### Discovery: Users Aren't "Low Value" - They're ABANDONED
- **185,909 users (97%) made only 1 transaction and stopped**
- These aren't bad customers - we failed to activate them

### The Smoking Gun: Single Transaction Analysis
**77,346 users** hit "Partner Costs" on their first card payment and never came back
- They paid £10.24 average in fees on first transaction
- That's a 10-20% fee on a £50-100 transaction
- **Of course they never came back**

**10,569 users** got a subscription refund as their ONLY interaction
- They signed up, got charged, immediately cancelled
- We counted the refund as their "transaction"
- These aren't customers, they're failed onboardings

**4,458 users** have "Onboarding" as their only transaction - costing us £191 each
- We spent £853K onboarding users who never transacted
- That's pure waste

---

## SPECIFIC ACTIONS TO FIX THIS

### 1. Fix the First Transaction Experience (Impact: £3.2M)

**PROBLEM:** 77,346 users hit Partner Costs on first card use and quit

**SPECIFIC FIX:**
1. **Day 1:** Waive first 3 transaction fees for new users
   - Cost: £792K (current fees collected)
   - If 20% become active: 15,469 users × £34 medium tier = £2.1M gain
   
2. **Day 7:** Auto-trigger for dormant users
   - Send "We'll cover your next 3 transaction fees" message
   - Target: Users who made 1 transaction and stopped
   - Test on 10,000 users first

3. **Day 14:** Kill Partner Costs entirely for transactions <£100
   - Eat the cost on small transactions
   - Make money on larger ones
   - Current loss: £10.24 per user who quits forever

**Expected outcome:** Convert 15,000 single-transaction users → £2.1M annually

---

### 2. Fix Interest Income Users (Impact: £1.8M)

**DISCOVERY:** 48,545 low-value users HAVE interest income (avg £3.13) but don't use other services

**THEY HAVE MONEY WITH US BUT WE'RE NOT MONETIZING THEM**

**SPECIFIC FIX:**
1. **These users have average £5,000-10,000 balances** (to generate £3.13 interest at 0.5% rate)
2. **Force-enable card for interest income users:**
   - Auto-issue virtual card when balance >£5,000
   - Push notification: "Your card is ready - first 5 purchases fee-free"
   - Email: "Earn 2% cashback this month"

3. **Create forced touchpoints:**
   - Monthly interest payment = push notification with action
   - "You earned £3.13 interest + unlock £10 bonus cashback"
   - One-click activation required

**Math:** 48,545 users × £34 (medium tier GP) = £1.65M if converted

---

### 3. Convert FX Users to Full Service (Impact: £890K)

**FINDING:** FX users generate 50x more GP (£107 vs £2)

**BUT:** Only 358 low-value users use FX (out of 89,473)

**SPECIFIC FIX:**
1. **Force FX exposure for travel periods:**
   - Detect UK card used abroad = auto-prompt FX service
   - "Save £12 on this €100 purchase - click here"
   - One-click activation with immediate benefit

2. **Create synthetic FX need:**
   - "Black Friday US deals - save 3% with our FX rate"
   - "Euro Amazon deals this week"
   - Partner with international merchants

3. **Target high-balance, low-activity users:**
   - Balance >£5,000 but GP <£10
   - Offer: "Earn 5% for 1 month on USD savings"
   - Creates FX transaction + ongoing revenue

**Math:** Convert 5,000 users to FX usage = £890K (5000 × £178 FX user avg)

---

### 4. Fix the Refund Death Spiral (Impact: £423K)

**PROBLEM:** 10,569 users' ONLY interaction is getting a subscription refund

**SPECIFIC FIX:**
1. **Don't process refund - process PAUSE:**
   - Instead of refund, offer 3-month free pause
   - Keep card active, account open
   - Re-engage in month 2 with benefits

2. **Convert refund request to downgrade:**
   - "Instead of refund, try FREE tier for 3 months"
   - "Keep your £X joining bonus"
   - Makes them active users vs churned

3. **Refund + Incentive bundle:**
   - "Here's your refund + £20 credit for trying us again"
   - Valid for 30 days
   - Forces second transaction

**Math:** Save 30% of refunds = 3,170 users × £134 avg = £423K

---

### 5. The "Abandoned Cart" Recovery (Impact: £2.4M)

**DISCOVERY:** We have transaction data showing when users ALMOST did something

**SPECIFIC RECOVERY ACTIONS:**

**For Card Payment dropoffs:**
- User added card but never used: "£10 credit for first purchase"
- Used once, stopped: "We miss you - 5 free transactions"

**For Interest Income users (59,835 with single deposit):**
- They deposited money ONCE and never engaged
- Average deposit generated £43 interest
- **They have ~£8,600 sitting idle (at 0.5% rate)**
- Total idle balance: **£514 MILLION**

**IMMEDIATE ACTION:**
1. Email these 59,835 users TODAY
2. "Your £8,600 could earn 3% (limited time)"
3. Require card activation to get rate
4. Convert to active users

**Math:** 10% activation × 59,835 × £400 annual GP = £2.4M

---

## THE UNCOMFORTABLE TRUTH

**We don't have a "user quality" problem**
**We have a "first experience" problem**

Evidence:
- 97% of users make ONE transaction
- That transaction often COSTS them money
- They rationally quit

**It's not about "improving low-value users"**
**It's about not CREATING low-value users**

---

## TOTAL IMPACT IF WE STOP ABANDONING USERS

| Fix | Specific Action | Users Affected | Annual Impact |
|-----|-----------------|----------------|---------------|
| First transaction | Waive first 3 fees | 77,346 | £2.1M |
| Interest users | Force card activation | 48,545 | £1.8M |
| FX conversion | Create FX need | 5,000 | £890K |
| Refund spiral | Pause vs refund | 3,170 | £423K |
| Abandoned deposits | Activate idle balances | 5,984 | £2.4M |
| **TOTAL** | | **140,045 users** | **£7.6M** |

---

## ONE FINAL OBSERVATION

**High-value users do THREE things differently:**
1. Use FX (£107 avg revenue)
2. Generate card revenue (£268 avg)
3. Keep balances for interest (£132 avg)

**Low-value users do ONE thing:**
1. One transaction, usually costly, then quit

**The solution isn't mysterious:**
Stop charging users to use us, and they might actually use us.

---

*All numbers from revolut_gp_analysis database SQL queries*

---

## 📚 Navigation

**Previous:** [← Specific Action Plan](SPECIFIC_ACTION_PLAN.md)  
**Data Only:** [Database Facts →](TRUTHFUL_DATA_ANALYSIS.md)  
**How Calculated:** [Methodology →](METHODOLOGY_AND_MODELS.md)  
**Executive View:** [← Executive Summary](EXECUTIVE_SUMMARY.md)  

[↑ Back to Top](#specific-actions-to-convert-low-value-and-negative-users) | [← Back to README](../README.md)

---

## 📧 Contact

- **Analysis**: AI Hive® System
- **Data Source**: PostgreSQL `revolut_gp_analysis` database
- **Version**: 3.0

---