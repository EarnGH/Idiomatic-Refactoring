1. **Exception Classes Simplification**:
   - Removed the `__init__` method from `BadDomainError` and `DNSResolveError` since they only set a message attribute. The base `Exception` class already handles message storage, so this is redundant.

2. **String Manipulation**:
   - Used `rstrip(".")` to remove the trailing dot from the domain, which is more concise and clear than checking and slicing manually.

3. **Regular Expressions**:
   - Added a raw string `r` prefix to the regular expression pattern to avoid issues with escape sequences.

4. **Loop and Conditionals**:
   - Replaced the `while not last` loop with a `while True` loop and used a `break` statement for clarity and to avoid maintaining a separate `last` variable.

5. **Function Name Retrieval**:
   - Used `function.__name__` to get the function name instead of `sys._getframe().f_code.co_name`, which is more readable and avoids using a private method.

6. **DNS Resolver Update**:
   - Replaced the deprecated `query` method with `resolve` in the `get_dns_records` function, which is the updated method in the `dnspython` library.

7. **List Comprehension**:
   - Used `extend` with a generator expression to add decoded strings to the `records` list, which is more Pythonic and concise.

These changes improve the readability and maintainability of the code by using more idiomatic Python constructs and reducing unnecessary complexity. The behavior and performance remain consistent with the original implementation.
