1. **Use of `Path` from `pathlib`:** 
   - Replaced `os.path` operations with `Path` from `pathlib` for more readable and concise path manipulations.

2. **Set for `IMG_FORMATS`:**
   - Changed `IMG_FORMATS` from a list to a set for faster membership testing.

3. **Simplified `is_xss_image`:**
   - Removed unnecessary list comprehension and used a generator expression directly in `all()`.

4. **Use of `choice` from `random`:**
   - Replaced `randint` with `choice` for selecting a random element from a list, which is more direct and readable.

5. **String Formatting:**
   - Used f-strings for more readable and concise string formatting.

6. **Refactored `get_complist`:**
   - Extracted the logic for getting the component list into a separate function to avoid repetition and improve readability.

7. **Simplified `filter_avatars`:**
   - Used `Path.iterdir()` to iterate over files in a directory and filter them based on their suffix.

8. **Simplified `existing_avatars`:**
   - Used list comprehensions for more concise and readable code.

9. **Error Handling:**
   - Used `Path.unlink()` for file deletion, which is more idiomatic with `pathlib`.

10. **Effect on Behavior, Performance, Readability, or Semantics:**
    - The refactored code improves readability and maintainability by using Pythonic idioms and modern libraries.
    - Performance is slightly improved with the use of sets for membership testing and more efficient path handling.
    - The behavior and semantics of the code remain unchanged, ensuring the same functionality with cleaner code.
