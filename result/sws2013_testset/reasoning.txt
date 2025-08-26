1. **Assertion to Exception**: 
   - Changed `assert` to a more informative `ValueError` for input validation. Assertions are typically used for debugging purposes and can be disabled in optimized code, whereas exceptions are more appropriate for handling invalid input in production code.

2. **Set for Membership Test**:
   - Used a set `{"dev", "eval"}` for the membership test instead of a list. Sets provide O(1) average time complexity for membership tests, which is more efficient than lists.

3. **Path Concatenation**:
   - Simplified path concatenation by chaining operations directly on `Path` objects. This is more readable and leverages the `Path` class's capabilities.

4. **List Comprehensions**:
   - Replaced loops with list comprehensions in `parse_ecf` and `parse_tlist` functions for more concise and readable code.

5. **Removed Unnecessary Imports**:
   - Removed the unused `re` import to clean up the code.

6. **Effect on Behavior, Performance, Readability, or Semantics**:
   - **Behavior**: The behavior remains unchanged, but the code now raises a `ValueError` with a clear message if an invalid split is provided.
   - **Performance**: Slightly improved performance due to the use of set for membership testing and list comprehensions.
   - **Readability**: Improved readability by using list comprehensions and chaining `Path` operations, making the code more concise and easier to understand.
   - **Semantics**: The semantics of the code remain the same, but the use of exceptions for input validation is more semantically appropriate for production code.
