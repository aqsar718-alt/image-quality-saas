# How to Set Up Stripe Payment (Pakistan / International) for Streamlit

Since full Stripe integration (Stripe Checkout via API) requires a backend server and can be complex to verify without a registered business in some regions, the **easiest MVP approach** is to use **Stripe Payment Links**.

## Step 1: Create a Stripe Account
1. Go to [stripe.com](https://stripe.com) and sign up.
2. Even if you are in Pakistan, you can often sign up for "Stripe Atlas" OR use a friend's details/LLC if available. **However, for testing, you do NOT need a verified bank account.**
3. **Important:** Switch the "Test Mode" toggle (top right corner) to **ON**. This allows you to create fake payments.

## Step 2: Create a Product
1. Go to **More > Product Catalogue** in the Dashboard.
2. Click **+ Add Product**.
3. Name: "Pro Plan Subscription".
4. Price: $9.00 / month (Recurring).
5. Save the product.

## Step 3: Create a Payment Link
1. Go to the Product you just created.
2. Look for the button **"Create Payment Link"**.
3. In the configuration page:
   - **Options**: You can allow promotion codes or collect tax addresses if you want.
   - **After Payment** (CRITICAL):
     - Select **"Don't show confirmation page"** (Redirect customer to your website).
     - Enter your Streamlit App URL with a success parameter.
     - Example for Localhost: `http://localhost:8501/?upgraded=true`
     - Example for Deployed App: `https://your-app-name.streamlit.app/?upgraded=true`
4. Click **Create Link**.
5. Copy the URL (e.g., `https://buy.stripe.com/test_...`).

## Step 4: Add Link to Code
1. Open `app.py`.
2. Find the line `STRIPE_LINK = "..."`.
3. Paste your test link there.

## Step 5: Test It
1. Run your app (`streamlit run app.py`).
2. Click "Upgrade to Pro".
3. Stripe will open. Use the test card numbers provided by Stripe (e.g., `4242 4242 4242 4242`).
4. Upon success, Stripe will redirect you back to `/?upgraded=true`.
5. Your app will detect this and show "🌟 Pro Plan Active".
