## Visitor Management System

### Overall Project Discription

As CUHK(SZ) accelerates its internationalization and increases its openness, the number of campus visitors has grown significantly. To handle this growth, the CUHK(SZ) Visitor Management System (VMS) was developed. This system digitizes the entire visitor reservation, approval, and registration process through a secure online platform.

The project is implemented using modern, separated architecture:

**The Backend** is implemented in `app.py` (the Python Flask server), which manages all business logic and API endpoints.

**The Data Layer** is defined by `sql/schema.sql`, which contains the MySQL table structures.

**The Frontend** is composed of two parts: the templates directory, which holds all server-rendered HTML pages (`index.html`, `register.html`, `user_dashboard.html`, `admin_dashboard.html`), and the static directory. This static folder contains the shared stylesheet `style.css` and the client-side `main.js` file, which handles all user interactions and asynchronous API.

The system is designed to serve two distinct roles: the **User (Visitor)**, who makes reservations, and the **Administrator**, who approves requests and manages the system.

### Getting Started

These instructions will help you run the code on your local machine for development and testing purposes.

#### 1. Prerequisites

You will need the following software installed on your system:

* **Python** (Recommended: Python 3.x)
* **pip** (Python package installer)

#### 2. Installing Dependencies

Open the folder `project_visitor_management_system_webfront` in your vscode. Please run the following code in the powershell to set up your environment.

```bash
pip install -r requirements.txt
```

If you still have libraries that haven't been installed, please `pip` by yourself.

### Link to database

The project is based on MySQL database, you should active your MySQL database and run `schema.sql` file under `sql` folder to create `visitor_management_system` database and 3 different tables.

Next, link to your own MySQL database by setting the parameters in `app.py`. 

```python
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root', #please change to your user name 
    'password': '...', #please change to your own password.
    'database': 'visitor_management_system'
}
```

So in your code it should looks like

```python
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'YOUR OWN USERNAME', 
    'password': 'YOUR OWN PASSWORD', 
    'database': 'visitor_management_system'
}
```

### Run the code
1. Run `app.py` first by 

    ```bash
    python app.py
    ```

    The powershell should looks like
    ```bash
    * Serving Flask app 'app'
    * Debug mode: on
    WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
    * Running on http://127.0.0.1:5000
    Press CTRL+C to quit
    * Restarting with stat
    Database connection pool initialized successfully.
    * Debugger is active!
    * Debugger PIN: 418-393-327
    ```

2. Open the webpage `http://127.0.0.1:5000` (or whatever shown on your powershell), you will see the login page. 
