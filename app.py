import json
from pathlib import Path

import streamlit as st


MENU_PATH = Path(__file__).with_name("menu.json")
SUGAR_OPTIONS = ["正常糖", "少糖", "半糖", "微糖", "無糖"]
ICE_OPTIONS = ["正常冰", "少冰", "微冰", "去冰", "熱飲"]


def load_menu():
    """Read the drink names and prices from menu.json."""
    with MENU_PATH.open(encoding="utf-8") as menu_file:
        menu = json.load(menu_file)

    drinks = menu.get("drinks", [])
    if not drinks or any(
        not drink.get("name") or not isinstance(drink.get("price"), int)
        for drink in drinks
    ):
        raise ValueError("menu.json 需要至少一種飲料，且每種飲料都要有名稱和整數價格。")
    return menu, drinks


def calculate_total_cups(order_items):
    """Return the total number of cups in an order."""
    return sum(item["quantity"] for item in order_items)


def calculate_total_amount(order_items):
    """Return the total price of all items in an order."""
    return sum(item["price"] * item["quantity"] for item in order_items)


def main():
    st.set_page_config(page_title="班級飲料團購點單", page_icon="🧋")
    st.title("班級飲料團購點單")

    if st.session_state.get("submitted_order"):
        order = st.session_state.submitted_order
        st.success("訂單已送出！如需修改或取消，請聯絡團主。")
        st.subheader(f"{order['shop_name']}｜訂單內容")
        st.write(f"訂購者：{order['name']}")
        st.write(f"聯絡方式：{order['contact']}")
        for item in order["items"]:
            st.write(
                f"{item['name']}｜{item['sugar']}｜{item['ice']}｜"
                f"{item['quantity']} 杯｜NT${item['price'] * item['quantity']}"
            )
        st.write(f"**共 {calculate_total_cups(order['items'])} 杯**")
        st.write(f"**應付金額：NT${calculate_total_amount(order['items'])}**")
        st.stop()

    try:
        menu, drinks = load_menu()
    except (OSError, json.JSONDecodeError, ValueError) as error:
        st.error(f"無法讀取菜單：{error}")
        st.stop()

    st.subheader(menu.get("shop_name", "今日菜單"))
    if menu.get("note"):
        st.caption(menu["note"])

    name = st.text_input("訂購者姓名")
    contact = st.text_input("訂購者聯絡方式")
    item_count = st.number_input("飲料品項數", min_value=1, max_value=8, value=1, step=1)

    st.subheader("選擇飲料")
    order_items = []
    drink_names = [drink["name"] for drink in drinks]
    drinks_by_name = {drink["name"]: drink for drink in drinks}

    for index in range(int(item_count)):
        st.markdown(f"**第 {index + 1} 種飲料**")
        drink_col, sugar_col, ice_col, quantity_col = st.columns([2, 1, 1, 1])
        selected_name = drink_col.selectbox(
            "飲料", drink_names, key=f"drink_{index}"
        )
        sugar = sugar_col.selectbox("甜度", SUGAR_OPTIONS, key=f"sugar_{index}")
        ice = ice_col.selectbox("冰塊", ICE_OPTIONS, key=f"ice_{index}")
        quantity = quantity_col.number_input(
            "數量", min_value=1, max_value=20, value=1, step=1, key=f"quantity_{index}"
        )
        drink = drinks_by_name[selected_name]
        order_items.append(
            {
                "name": selected_name,
                "price": drink["price"],
                "sugar": sugar,
                "ice": ice,
                "quantity": int(quantity),
            }
        )

    st.subheader("訂單確認")
    for item in order_items:
        st.write(
            f"{item['name']}（{item['sugar']}、{item['ice']}）× {item['quantity']} 杯："
            f"NT${item['price'] * item['quantity']}"
        )
    st.write(f"**總杯數：{calculate_total_cups(order_items)} 杯**")
    total_amount = calculate_total_amount(order_items)
    st.write(f"**應付金額：NT${total_amount}**")

    if st.button("確認送出訂單", type="primary"):
        if not name.strip():
            st.error("請輸入訂購者姓名。")
        elif not contact.strip():
            st.error("請輸入訂購者聯絡方式。")
        else:
            st.session_state.submitted_order = {
                "shop_name": menu.get("shop_name", "今日菜單"),
                "name": name.strip(),
                "contact": contact.strip(),
                "items": order_items,
            }
            st.rerun()


if __name__ == "__main__":
    main()
