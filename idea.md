Product Listing & Bidding System – Rules & Specifications
1. User Roles
1.1 Admin

Admin has full control over:

Categories & sub-categories

Products

Tags

Referral system

Bidding rules

Inventory & availability

1.2 Customer (Buyer)

View products

Buy fixed-price products

Participate in bidding

Use referral codes (if applicable)

2. Category & Sub-Category Rules
2.1 Categories

Admin can create, update, disable, or delete categories

Category fields:

id

name

status (active / inactive)

created_at

2.2 Sub-Categories

Each sub-category must belong to exactly one category

Admin can create unlimited sub-categories under a category

Sub-category fields:

id

category_id

name

status (active / inactive)

created_at

2.3 Visibility Rules

Inactive categories or sub-categories:

Cannot be selected while adding products

Products under them are hidden from customers

3. Product Management Rules
3.1 Product Fields

Each product must have:

id (unique, auto-generated or admin-defined)

name

description

category_id

sub_category_id

price

quantity (number of items available)

images (minimum 1, maximum 4)

status (active / inactive)

created_at

3.2 Image Rules

Max 4 images per product

Allowed formats: JPG, PNG, WEBP

One image must be marked as primary

Image size limits defined by admin/system

3.3 Inventory Rules

If quantity = 0:

Product is automatically marked as Sold Out

Orders reduce quantity in real-time

Admin can manually adjust inventory

4. Product Tags System

Products can have multiple tags.

4.1 Available Tags

Sold Out (system-generated)

Premium (admin-defined)

Referral Only (visible only via referral link)

Bidding Enabled

4.2 Tag Rules

Sold Out:

Auto-applied when quantity = 0

Cannot be removed manually

Premium:

Manually assigned by admin

Referral Only:

Product is hidden from public listings

Accessible only via valid referral link

Bidding Enabled:

Product appears in the bidding section

5. Referral System Rules
5.1 Referral Code Creation

Admin can create referral codes from admin panel

Referral fields:

code

discount_type (percentage / fixed)

discount_value

expiry_date

usage_limit

status (active / inactive)

5.2 Referral Code Behavior

Referral code can:

Apply discount

Unlock referral-only products

Referral usage is tracked per order

Expired or disabled codes cannot be used

6. Fixed-Price Purchase Rules

If product is not bidding-enabled:

Customer can directly buy at listed price

If product is bidding-enabled:

Direct buy is disabled unless max-value is enabled

7. Bidding System Rules
7.1 Bidding Product Setup (Admin)

For each bidding product:

minimum_bid_value (required)

maximum_buy_value (optional)

bidding_start_time

bidding_end_time

auto_close_on_max_value (true/false)

7.2 Bidding Visibility

Bidding products appear in a separate Bidding Section

Product detail page shows:

Current highest bid

Minimum next bid

Time remaining

Max buy price (if enabled)

8. Bidding Rules (Customer)
8.1 Placing a Bid

Bid must be:

Greater than current highest bid

Greater than or equal to minimum bid increment

User cannot place bids after bidding end time

8.2 Maximum Buy Value (Instant Buy)

If maximum_buy_value is enabled:

User can instantly buy product at max value

Bidding immediately ends

Product is marked as Sold

If disabled:

Product can only be won via bidding

8.3 Bidding End Conditions

Bidding ends when:

End time is reached

OR max buy value is used

OR admin manually closes bidding

9. Winner & Order Creation
9.1 Winning Rules

Highest bidder at bidding end wins

Winner must complete payment within a defined time (e.g. 24 hours)

If payment fails:

Admin can reopen bidding

OR offer product to next highest bidder

9.2 Order Creation

Winning bid creates an order

Inventory is reduced

Product is removed from bidding section

10. Admin Controls & Safety Rules
10.1 Admin Overrides

Admin can:

Cancel a bid

Disable a product

End bidding early

Refund orders

Block users from bidding

10.2 Audit Logs

System must log:

Product creation/update

Price changes

Bidding actions

Referral usage

Admin overrides

11. UI / UX Rules (High-Level)

Separate tabs/sections:

All Products

Premium Products

Referral Products

Bidding Products

Clear labels:

“Sold Out”

“Premium”

“Instant Buy Available”

Countdown timer for bidding products

12. Future-Ready Considerations (Optional)

Multi-vendor support

Product reviews

Bid history visibility

Automatic bid increments

Wallet / escrow for bidding


13. Influencer / Person-Based Referral System
13.1 Referral Owner Types

The system supports person-based referrals for:

Influencers

Marketing partners

Affiliates

Sales agents

Each referral code is owned by a person.

13.2 Referral Person (Influencer) Entity

Each referral person must have:

id

name

email

phone (optional)

type (influencer / affiliate / marketing / other)

status (active / inactive)

created_at

13.3 Referral Code Linked to Person

Each referral code is linked to one referral person.

Referral Code Fields

code (unique)

referral_person_id

discount_type (percentage / fixed)

discount_value

expiry_date

usage_limit (optional)

minimum_order_value (optional)

status (active / inactive)

13.4 Referral Discount Rules

When a customer uses a referral code:

Discount is applied at checkout

Discount value comes only from the referral code

Discount types:

Percentage (e.g. 10%)

Fixed amount (e.g. $20)

Discount cannot exceed product price

Referral discount cannot stack with other promo codes (unless admin allows)

13.5 Referral Tracking Rules

For every successful order using a referral code, system must store:

order_id

referral_code

referral_person_id

customer_id

discount_given

order_total

created_at

This data is used for:

Performance tracking

Commission calculation

Marketing analytics

13.6 Referral Link Behavior

Each referral code generates a unique shareable URL

Example behavior:

User visits site via referral link

Referral code is stored in session / cookie

If purchase happens later, referral is still applied (within validity window)

13.7 Referral Validity Rules

Referral discount is applied only if:

Referral code is active

Referral person is active

Code is not expired

Usage limit is not exceeded

Order meets minimum order value (if set)

If any condition fails:

Referral code is rejected at checkout

13.8 Referral with Bidding Products
13.8.1 Fixed-Price Products

Referral discount applies directly on product price

13.8.2 Bidding Products

Referral discount applies:

Only after bidding is won

Discount is calculated on final winning bid price

Referral discount does not affect bidding values

Minimum bid

Maximum buy value

13.9 Referral Commission Logic (Optional – Future)

Admin may optionally configure commission rules:

Commission percentage or fixed amount per sale

Commission calculated on:

Product price

OR discount-adjusted price

Commission payout rules:

Paid after order completion

Cancelled/refunded orders invalidate commission

13.10 Admin Panel Controls (Referral Persons)

Admin can:

Create/edit/deactivate referral persons

Assign multiple referral codes to one person

View sales generated by each referral person

View total discount given per referral

Export referral performance reports

13.11 Abuse Prevention Rules

Self-referral prevention (optional)

Max referral usage per customer (optional)

IP/device abuse detection (optional)

Manual referral blocking by admin

13.12 UI / UX Rules (Referral)

Referral code auto-applies when visiting referral link

Discount clearly shown at checkout:

“Referral Discount Applied: -$XX”

Influencer name may be displayed (optional)

🔥 Summary (One-liner for Claude)

Each referral code is linked to a referral person (influencer/affiliate). When a customer purchases using that code, the customer receives the defined discount, and the system tracks the sale against that referral person for reporting and optional commission.