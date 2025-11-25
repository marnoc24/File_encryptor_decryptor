import os
import dearpygui.dearpygui as dpg
from crypto_engine import CryptoManager

dpg.create_context()
crypto_manager = CryptoManager()
selected_file_path = ""


def callback_file_selected(sender, app_data):
    global selected_file_path
    print("DEBUG Dialog:", app_data)

    if "selections" in app_data and app_data["selections"]:
        full_path = list(app_data["selections"].values())[0]
        selected_file_path = full_path

        dpg.set_value("input_file_path", selected_file_path)
        dpg.set_value("status_text", "File selected. Enter password.")
        dpg.configure_item("status_text", color=(255, 255, 255))

        print(f"Selected: {selected_file_path}")
    else:
        path_candidate = app_data.get("file_path_name", "")
        if path_candidate.endswith(".*"):
            path_candidate = path_candidate[:-2]

        selected_file_path = path_candidate
        dpg.set_value("input_file_path", selected_file_path)


def callback_run_crypto(sender, app_data, user_data):
    password = dpg.get_value("input_password")
    file_path = dpg.get_value("input_file_path")
    mode = user_data

    print(f"Trying to {mode} file: '{file_path}'")

    if not file_path or not os.path.exists(file_path):
        dpg.set_value("status_text", f"ERROR: File not found:\n{file_path}")
        dpg.configure_item("status_text", color=(255, 0, 0))
        return

    if not password:
        dpg.set_value("status_text", "ERROR: Password cannot be empty!")
        dpg.configure_item("status_text", color=(255, 0, 0))
        return

    dpg.set_value("status_text", "Processing... (this may take a moment)")
    success = False
    msg = ""

    if mode == "encrypt":
        success, msg = crypto_manager.encrypt_file(file_path, password)
        action_name = "Encryption"
    else:
        success, msg = crypto_manager.decrypt_file(file_path, password)
        action_name = "Decryption"

    if success:
        dpg.set_value(
            "status_text",
            f"SUCCESS: {action_name} completed!\nSaved as: {os.path.basename(msg)}",
        )
        dpg.configure_item("status_text", color=(0, 255, 0))
        dpg.set_value("input_password", "")
    else:
        dpg.set_value("status_text", f"ERROR: {msg}")
        dpg.configure_item("status_text", color=(255, 0, 0))


with dpg.file_dialog(
    directory_selector=False,
    show=False,
    callback=callback_file_selected,
    tag="file_dialog_id",
    width=700,
    height=400,
):
    dpg.add_file_extension(".*")
    dpg.add_file_extension(".enc", color=(0, 255, 0, 255))

with dpg.window(tag="Primary Window"):
    dpg.add_text("File Encrypt/Decrypt", color=(0, 200, 255))
    dpg.add_separator()
    dpg.add_spacer(height=10)

    dpg.add_text("Step 1: Choose a file")
    with dpg.group(horizontal=True):
        dpg.add_button(
            label="Browse...",
            callback=lambda: dpg.show_item("file_dialog_id"),
        )
        dpg.add_input_text(
            tag="input_file_path",
            hint="<-- Click the button",
            readonly=True,
            width=400,
        )

    dpg.add_spacer(height=20)

    dpg.add_text("Step 2: Enter password")
    dpg.add_input_text(
        tag="input_password",
        label="Password",
        password=True,
        width=200,
    )

    dpg.add_spacer(height=20)

    dpg.add_text("Step 3: Choose action")
    with dpg.group(horizontal=True):
        dpg.add_button(
            label="ENCRYPT FILE",
            width=150,
            height=50,
            callback=callback_run_crypto,
            user_data="encrypt",
        )
        dpg.add_button(
            label="DECRYPT FILE",
            width=150,
            height=50,
            callback=callback_run_crypto,
            user_data="decrypt",
        )

    dpg.add_spacer(height=20)
    dpg.add_separator()

    dpg.add_text("Status:")
    dpg.add_text("Waiting for action...", tag="status_text")

dpg.create_viewport(title="File Encryptor Decryptor by Emes", width=600, height=500)
dpg.setup_dearpygui()
dpg.show_viewport()
dpg.set_primary_window("Primary Window", True)
dpg.start_dearpygui()
dpg.destroy_context()