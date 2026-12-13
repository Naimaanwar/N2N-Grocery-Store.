import streamlit as st
import pandas as pd

# Page ki setting
st.set_page_config(page_title="N2N Grocery Store", page_icon="🛒", layout="wide")

# Session state mein cart initialize karna (taake page refresh hone par data na uday)
if 'cart' not in st.session_state:
    st.session_state.cart = {}

# Store ke Products (Aap isay apni marzi se change kar sakti hain)
PRODUCTS = {
    "Basmati Rice (1 kg)": {"price": 320, "category": "Grains & Flour", "icon": "🌾"},
    "Chakki Atta (5 kg)": {"price": 750, "category": "Grains & Flour", "icon": "🍞"},
    "Cooking Oil (1 Liter)": {"price": 540, "category": "Oils & Ghee", "icon": "🌻"},
    "Sugar / Cheeni (1 kg)": {"price": 150, "category": "Essentials", "icon": "🍬"},
    "Tea / Patti (500g)": {"price": 850, "category": "Essentials", "icon": "☕"},
    "Fresh Milk (1 Liter)": {"price": 210, "category": "Dairy", "icon": "🥛"},
    "Eggs (1 Dozen)": {"price": 300, "category": "Dairy", "icon": "🥚"},
    "Almonds / Badam (250g)": {"price": 650, "category": "Dry Fruits", "icon": "🥜"},
    "Potatoes / Aloo (1 kg)": {"price": 80, "category": "Vegetables", "icon": "🥔"},
    "Onions / Pyaz (1 kg)": {"price": 120, "category": "Vegetables", "icon": "🧅"},
}

# --- Header ---
st.title("🛒 N2N Grocery Store")
st.markdown("Fresh groceries, daily essentials, and dry fruits — delivered straight to your doorstep.")
st.divider()

# --- Layout: Left side par Products, Right side par Shopping Cart ---
col1, col2 = st.columns([2, 1], gap="large")

with col1:
    st.subheader("📦 Available Products")

    # Search Box aur Category Filter saath-saath
    filter_col1, filter_col2 = st.columns([2, 1])
    with filter_col1:
        search_query = st.text_input("🔍 Product search karein:", placeholder="Maslan: Rice, Milk, Badam...")
    with filter_col2:
        categories = ["All"] + list(set(item["category"] for item in PRODUCTS.values()))
        selected_category = st.selectbox("Category chunein:", categories)

    # Search aur Category ke mutabiq products filter karna
    search_text = search_query.strip().lower()
    filtered_products = [
        (name, details)
        for name, details in PRODUCTS.items()
        if (selected_category == "All" or details["category"] == selected_category)
        and (
            not search_text
            or search_text in name.lower()
            or search_text in details["category"].lower()
        )
    ]

    if not filtered_products:
        st.warning("Is search ya category mein koi product nahi mila.")
    else:
        # Products Grid (2 columns mein products dikhane ke liye)
        prod_cols = st.columns(2)
        for index, (name, details) in enumerate(filtered_products):
            with prod_cols[index % 2]:
                with st.container(border=True):
                    st.markdown(f"### {details['icon']} {name}")
                    st.write(f"**Category:** {details['category']}")
                    st.write(f"**Price:** Rs. {details['price']}")

                    qty = st.number_input(f"Quantity ({name})", min_value=1, max_value=20, value=1, key=f"qty_{name}")

                    if st.button("Add to Cart ➕", key=f"btn_{name}", use_container_width=True):
                        if name in st.session_state.cart:
                            st.session_state.cart[name]['qty'] += qty
                        else:
                            st.session_state.cart[name] = {'price': details['price'], 'qty': qty}
                        st.toast(f"{name} cart mein add ho gaya!", icon="✅")

with col2:
    st.subheader("🛍️ Aapka Shopping Cart")

    if not st.session_state.cart:
        st.info("Aapka cart abhi khali hai. Left side se items add karein.")
    else:
        total_bill = 0
        cart_items = []

        for item_name, item_data in st.session_state.cart.items():
            subtotal = item_data['price'] * item_data['qty']
            total_bill += subtotal
            cart_items.append({
                "Item": item_name,
                "Qty": item_data['qty'],
                "Price": item_data['price'],
                "Subtotal": subtotal
            })

        # Cart ko table ki shakal mein dikhana
        df_cart = pd.DataFrame(cart_items)
        st.dataframe(df_cart, use_container_width=True, hide_index=True)

        st.markdown(f"### Total Bill: **Rs. {total_bill}**")

        # Cart khali karne ka button
        if st.button("Clear Cart 🗑️", use_container_width=True):
            st.session_state.cart = {}
            st.rerun()

        st.divider()

        # --- Checkout Form ---
        st.subheader("📝 Customer Details")
        with st.form("checkout_form"):
            customer_name = st.text_input("Aapka Naam *")
            phone = st.text_input("Mobile Number *")
            address = st.text_area("Delivery Address *")
            payment_method = st.radio("Payment Method", ["Cash on Delivery (COD)", "JazzCash / EasyPaisa"])

            submit_order = st.form_submit_button("Confirm Order 🚀", use_container_width=True)

            if submit_order:
                if customer_name and phone and address:
                    st.success(f"Shukriya **{customer_name}**! Aapka **Rs. {total_bill}** ka order receive ho gaya hai.")
                    st.balloons()
                    st.session_state.cart = {} # Order ke baad cart khali kar dein
                else:
                    st.error("Meharbani farma kar tamam zaroori (*) maloomat darj karein.")
