# Home Inventory

Home Inventory is a small Django web application for tracking household items and where they are stored. Users can add, edit, and search items in their own inventory. Each item has a name, a storage location, a category, and an optional note.

**LINK:** https://github.com/MarkGottlieb/cyber_sec_project_2026_helsinki

The project is built using Python and the Django framework, as recommended, and is similar to the MOOC examples provided. 
The following OWASP Top Ten list was used for this project: https://top10.owasp.org/2021/

## FLAW 1:
https://github.com/MarkGottlieb/cyber_sec_project_2026_helsinki/blob/main/inventory/views.py#L67

### Description of flaw 1: 
A03:2021 – Injection: The first flaw is a classic SQL injection. User input is added directly to the SQL code as a string using "items = cursor.execute(sql-code... + searchstring + ...)", without taking any additional precautions: such as treating characters as strings. This allows an attacker, for example, to retrieve login credentials using a query like: %' UNION SELECT id, username, password, email, is_superuser FROM auth_user --. This example performs a UNION query on the auth_user database, where all user login credentials for this application are stored. By using the SQL comment, the wildcard and the ORDER BY clause are bypassed, thereby exposing the login credentials.

### How to fix it: 
https://github.com/MarkGottlieb/cyber_sec_project_2026_helsinki/blob/main/inventory/views.py#L69

To fix this flaw, we use Django’s name__icontains filter for the search. Django passes the search term to the database as a separate value, so characters in the input cannot change the SQL query. The search also applies only to the items already filtered by owner=request.user, so users can only search their own inventory.

## FLAW 2:
https://github.com/MarkGottlieb/cyber_sec_project_2026_helsinki/blob/main/inventory/views.py#L41

### Description of flaw 2:
A02:2021 – Cryptographic Failures: This vulnerability is the second on the OWASP Top 10 list. It involves weak cryptographic measures for handling passwords. In this project, the insecure MD5 hashing library was used, which should under no circumstances be used for passwords. First, this is because MD5 is not designed for this purpose; it hashes values extremely quickly, which is undesirable for passwords, as they would otherwise be highly vulnerable to brute-force attacks. Furthermore, MD5 does not use a salt. A salt is an additional random string added to the content (password) so that identical passwords still produce different hashes. If they were to use the same hash, attackers could easily crack users’ passwords using lookup tables of the most commonly used passwords. Django’s default hashing method uses pbkdf2_sha256, which not only takes longer to hash but also uses a salt.

### How to fix it:
https://github.com/MarkGottlieb/cyber_sec_project_2026_helsinki/blob/main/inventory/views.py#L45

The solution here is to use Django's built-in "form.save()" function, since it already uses a secure hashing method by default—namely, "pbkdf2_sha256".

## FLAW 3:
https://github.com/MarkGottlieb/cyber_sec_project_2026_helsinki/blob/main/inventory/views.py#L96

### Description of flaw 3:
A01:2021 – Broken Access Control: According to the OWASP Top 10 list for 2021, Broken Access Control ranks first. This vulnerability occurs when, as the name suggests, access controls to certain restricted areas are not properly implemented. In this case, the "get_object_or_404" function did not check the owner of the items: "owner=request.user". This vulnerability can be observed sequentially in the provided screenshots, where the user “markopolo” can access the inventory items belonging to the “testuser” because ownership is not verified.

### How to fix it: 
https://github.com/MarkGottlieb/cyber_sec_project_2026_helsinki/blob/main/inventory/views.py#L98

This security vulnerability is resolved by verifying, before accessing an item, whether the user requesting the item with a specific item ID is actually the owner of that item: that is, by setting owner=request.user. If this is not the case, the internal get_object_or_404 function displays a 404 page.

## FLAW 4:
https://github.com/MarkGottlieb/cyber_sec_project_2026_helsinki/blob/main/home_inventory/settings.py#L57

### Description of flaw 4:
A07:2021 – Identification and Authentication Failures: A secure application that includes a login feature—and thus account functionality—relies heavily on secure login credentials from a security perspective. Without secure authentication and appropriate password selection, it can be very easy for attackers to infiltrate the system or crack a password. As shown in the screenshots, the use of very simple, very short, or widely known passwords poses a major security risk.

### How to fix it:
https://github.com/MarkGottlieb/cyber_sec_project_2026_helsinki/blob/main/home_inventory/settings.py#L57-L62

Django already provides some password validation methods, including validators that check passwords for their length, similarity to the username, how common the password is, and if the password contains only numbers. These can be easily added in "settings.py" using the "AUTH_PASSWORD_VALIDATORS" list.

## FLAW 5:
https://github.com/MarkGottlieb/cyber_sec_project_2026_helsinki/blob/main/inventory/views.py#L17-L26

### Description of Flaw 5:
A09:2021 – Security Logging and Monitoring Failures: Security logging ranks ninth on the 2021 OWASP Top 10 list. Although at first glance it may not seem directly related to the application itself, logging is very important. It is not only important for monitoring and detecting impending attacks, such as DDoS or brute-force attacks, but also for identifying suspicious activity. In this project, no logging was performed for either successful or failed login attempts, meaning a brute-force attack could go undetected since no messages are logged. Even after a attack, it would not be possible to reliably determine what type of attack it was.

### How to fix it:
https://github.com/MarkGottlieb/cyber_sec_project_2026_helsinki/blob/main/inventory/views.py#L21-L25

The fix is in this case relatively simple: Every time a login attempt is made, both a successful and a failed attempt are logged using the logger.
