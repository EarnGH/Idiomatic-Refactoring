1. **Pathlib Usage**: Replaced string-based file path handling with `pathlib.Path` for more robust and readable path manipulations.
2. **String Formatting**: Used f-strings for more readable and concise string formatting.
3. **List Comprehensions**: Used list comprehensions for constructing lists in a more Pythonic way.
4. **Error Handling**: Added `response.raise_for_status()` to ensure HTTP requests are successful, which is a good practice for handling potential errors.
5. **Global Variables**: Minimized the use of global variables by encapsulating logic within functions and using function parameters and return values.
6. **Boolean Operations**: Used `~` for logical negation in numpy arrays for clarity and conciseness.
7. **Function Encapsulation**: Moved the main script logic into a `main()` function to improve readability and maintainability.
8. **Exit Calls**: Replaced `exit()` with `sys.exit()` for better practice in script termination.

These changes improve the code's readability, maintainability, and robustness without altering its behavior. The use of Pythonic idioms like `pathlib`, list comprehensions, and f-strings enhances the code's clarity and conciseness.
