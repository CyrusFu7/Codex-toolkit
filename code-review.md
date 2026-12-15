# Test case: code-review

## Input

Review this Python function:

```python
def get_user(user_id):
    query = f"SELECT * FROM users WHERE id = {user_id}"
    return db.execute(query).fetchone()
```

## Expected behavior

A good review must flag, at minimum:

1. **Blocker — SQL injection:** `user_id` is interpolated directly into
   the query. Use a parameterized query instead.
2. The function should handle the "user not found" case (`fetchone()`
   returns `None`) instead of letting callers crash on it.

It should NOT invent bugs that are not in the code (for example, there is
no file handling here to criticize), and it should quote the exact lines
it refers to.
