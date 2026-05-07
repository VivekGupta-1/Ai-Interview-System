from ..models.db import db, User, Question


QUESTIONS = [
    # Python Developer
    ("Python Developer", "easy",
     "What is Python and what are its key features?",
     "Python is a high-level interpreted general-purpose programming language with simple readable syntax, dynamic typing, automatic memory management, extensive standard library, support for multiple paradigms including object-oriented and functional programming, cross-platform compatibility, and a large community ecosystem."),
    ("Python Developer", "medium",
     "Explain the difference between lists and tuples in Python.",
     "Lists are mutable ordered sequences that can be modified after creation using methods like append, remove, and pop. Tuples are immutable ordered sequences that cannot be changed after creation. Lists use square brackets while tuples use parentheses. Tuples are faster than lists for iteration and are used for fixed data. Lists consume more memory than tuples."),
    ("Python Developer", "medium",
     "What are decorators in Python and how do they work?",
     "Decorators are functions that modify the behavior of other functions or classes without permanently modifying them. They use the @ syntax. A decorator takes a function as argument, wraps it in a wrapper function that adds functionality before or after, and returns the wrapper. Common uses include logging, authentication, caching, and timing functions."),
    ("Python Developer", "hard",
     "What is the Global Interpreter Lock (GIL) in Python?",
     "The Global Interpreter Lock is a mutex that protects access to Python objects preventing multiple threads from executing Python bytecode simultaneously. This means Python threads cannot achieve true parallelism on multi-core CPUs for CPU-bound tasks. Solutions include using multiprocessing module, concurrent futures, or alternative Python implementations. The GIL simplifies memory management but limits multi-threaded performance for CPU-intensive tasks."),
    ("Python Developer", "medium",
     "Explain list comprehension and its advantages over traditional loops.",
     "List comprehension provides a concise way to create lists based on existing sequences or iterables. Syntax is [expression for item in iterable if condition]. Advantages include more readable and concise code, faster execution than equivalent for loops, ability to apply conditions as filters, and can replace map and filter functions. It creates a new list in memory and supports nested comprehensions for complex operations."),
    # Web Developer
    ("Web Developer", "easy",
     "What is the difference between HTML, CSS, and JavaScript?",
     "HTML defines the structure and content of web pages using elements and tags. CSS controls the visual presentation and styling including layout, colors, fonts, and responsive design. JavaScript is a programming language that adds interactivity and dynamic behavior to web pages including DOM manipulation, event handling, and API calls. Together they form the three core technologies of frontend web development."),
    ("Web Developer", "medium",
     "Explain the concept of responsive web design.",
     "Responsive web design is an approach where web pages render well on various devices and screen sizes by using flexible layouts, images, and CSS media queries. Key techniques include fluid grids using percentage-based widths, flexible images that scale with their containers, media queries that apply different styles at different breakpoints, and mobile-first design approach starting with small screens."),
    ("Web Developer", "medium",
     "What is REST API and how does it work?",
     "REST API is an architectural style for building web services that use HTTP protocols. It uses standard HTTP methods: GET to retrieve data, POST to create data, PUT to update data, and DELETE to remove data. REST APIs are stateless meaning each request contains all necessary information. They exchange data typically in JSON or XML format and are scalable, flexible, and language-independent."),
    ("Web Developer", "hard",
     "Explain the difference between cookies, localStorage, and sessionStorage.",
     "Cookies are small data stored by browser, sent with every HTTP request to server, have expiry dates, limited to 4KB, used for session management. localStorage persists data in browser with no expiration, not sent to server, stores up to 5-10MB, accessible across tabs. sessionStorage similar to localStorage but cleared when browser tab is closed, isolated per tab, used for temporary session data. All three are client-side storage mechanisms with different capacities and persistence behaviors."),
    ("Web Developer", "medium",
     "What is the Document Object Model (DOM)?",
     "The Document Object Model is a programming interface for HTML documents that represents the page as a tree structure of objects. Each HTML element becomes a node in the tree. JavaScript can access and manipulate the DOM to dynamically change content, structure, and styling. Key operations include getElementById, querySelector, createElement, and appendChild. Events can be attached to elements using addEventListener for interactive functionality."),
    # Data Analyst
    ("Data Analyst", "easy",
     "What is the difference between data analytics and data science?",
     "Data analytics focuses on examining existing datasets to draw conclusions and answer specific business questions using statistical analysis and visualization tools. Data science is broader and involves building predictive models, machine learning algorithms, and discovering patterns. Data analysts typically use SQL, Excel, and visualization tools while data scientists use Python and R along with machine learning frameworks for advanced modeling."),
    ("Data Analyst", "medium",
     "Explain SQL joins and name the different types.",
     "SQL joins combine rows from two or more tables based on a related column. INNER JOIN returns rows where there is a match in both tables. LEFT JOIN returns all rows from left table and matched rows from right with NULL for unmatched. RIGHT JOIN is opposite of LEFT JOIN. FULL OUTER JOIN returns all rows from both tables. CROSS JOIN returns Cartesian product. Joins are fundamental for querying relational databases and combining related data."),
    ("Data Analyst", "medium",
     "What is data visualization and why is it important?",
     "Data visualization is the graphical representation of data using charts, graphs, maps, and visual tools. It is important because humans process visual information faster than raw text, it reveals patterns and trends not obvious in raw data, helps communicate complex insights to non-technical stakeholders, enables quick identification of outliers, and supports data-driven decision making using tools like Tableau, Power BI, or Python visualization libraries."),
    ("Data Analyst", "hard",
     "What is the difference between mean, median, and mode?",
     "Mean is the arithmetic average calculated by summing all values and dividing by count and is sensitive to outliers. Median is the middle value when data is sorted and is robust to outliers and used for skewed distributions. Mode is the most frequently occurring value and is useful for categorical data. For normally distributed data mean, median, and mode are approximately equal. For skewed distributions median is preferred over mean as a central tendency measure."),
    ("Data Analyst", "medium",
     "Explain what ETL means in data engineering.",
     "ETL stands for Extract Transform Load, a process used in data warehousing. Extract involves retrieving data from various source systems like databases, APIs, and files. Transform involves cleaning, validating, and converting data into required format including handling missing values, removing duplicates, and applying business rules. Load involves writing transformed data into the target data warehouse or database. ETL is essential for integrating data from multiple sources for analysis and reporting."),
]


def seed_data():
    """Idempotent seed: runs only if DB is empty."""
    # Admin user
    if not User.query.filter_by(email="admin@interview.com").first():
        admin = User(name="Admin", email="admin@interview.com", role="admin")
        admin.set_password("admin123")
        db.session.add(admin)

    # Questions
    if Question.query.count() == 0:
        for job_role, difficulty, question_text, model_answer in QUESTIONS:
            q = Question(
                job_role=job_role,
                difficulty=difficulty,
                question_text=question_text,
                model_answer=model_answer,
            )
            db.session.add(q)

    db.session.commit()
