## Visitor Management System

### Overall Structure

The project folder contains 3 parts: `VMS_report.pdf`, `VMS_demo.mp4` and a subfolder `project_visitor_management_system_webfront`

The structure of `project_visitor_management_system_webfront` is 

```txt
project_visitor_management_system_webfront
.
├── sql/
│   └── schema.sql
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
├── templates/
│   ├── admin_dashboard.html
│   ├── index.html
│   ├── register.html
│   └── user_dashboard.html
├── venv/
├── app.py
├── generate_sample_hashpw.py
├── readme.md
└── requirements.txt
```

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