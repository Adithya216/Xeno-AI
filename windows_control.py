import subprocess

# Applications Xeno is allowed to open
APPROVED_APPS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "file explorer": "explorer.exe",
    "explorer": "explorer.exe"
}


def open_application(app_name):

    app_name = app_name.lower().strip()

    if app_name not in APPROVED_APPS:
        return f"I don't have permission to open {app_name}."

    try:
        subprocess.Popen(
            [APPROVED_APPS[app_name]]
        )

        return f"Opening {app_name}."

    except Exception as error:
        return f"Unable to open application: {error}"


if __name__ == "__main__":

    print("XENO WINDOWS CONTROL TEST")

    while True:

        command = input(
            "\nEnter application name (or exit): "
        ).strip()

        if command.lower() == "exit":
            break

        print(open_application(command))