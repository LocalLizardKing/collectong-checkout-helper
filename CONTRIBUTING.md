# Contributing to Collectong Bot

First off, thank you for considering contributing to Collectong Bot! 🎉

## 🤝 How Can I Contribute?

### Reporting Bugs

**Before submitting a bug report:**
- Check the [issue tracker](../../issues) to see if it's already reported
- Read the [troubleshooting guide](SETUP_GUIDE.md#troubleshooting)
- Try the latest version

**When submitting a bug report, include:**
- Clear, descriptive title
- Steps to reproduce
- Expected vs actual behavior
- Screenshots (if applicable)
- Your environment (OS, Python version, Chrome version)
- Relevant log files from `Collectong_Bot/logs/`

### Suggesting Features

We love feature suggestions! Open an issue with:
- Clear description of the feature
- Why it would be useful
- How it should work
- Any examples from other projects

### Pull Requests

**Good first issues:**
- Documentation improvements
- Bug fixes
- Adding new payment methods
- Improving error messages
- Adding tests

**Before submitting a PR:**

1. Fork the repo
2. Create a branch: `git checkout -b feature/my-feature`
3. Make your changes
4. Test thoroughly (see TESTING_CHECKLIST.md)
5. Update documentation if needed
6. Commit with a clear message
7. Push and create a PR

**PR Checklist:**
- [ ] Code follows existing style
- [ ] All tests pass
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] No sensitive data committed
- [ ] Screenshots added (if UI changes)

## 📝 Style Guidelines

### Python Code Style

- Follow [PEP 8](https://pep8.org/)
- Use type hints where helpful
- Add docstrings to public functions
- Keep functions focused and small
- Comment complex logic

**Example:**
```python
def fetch_product(session: requests.Session, handle: str, timeout: float = 3) -> dict:
    """
    Fetch product JSON from Shopify API.

    Args:
        session: Requests session for connection pooling
        handle: Product handle (e.g., "limited-edition-item")
        timeout: Request timeout in seconds

    Returns:
        Product data dictionary from Shopify API

    Raises:
        requests.RequestException: On network errors
    """
    # Implementation
```

### Git Commit Messages

- Use present tense ("Add feature" not "Added feature")
- Be concise but descriptive
- Reference issues when applicable

**Format:**
```
type: Brief description (50 chars or less)

More detailed explanation if needed (wrap at 72 chars).

- Bullet points are okay
- Reference issues: Fixes #123

Co-authored-by: Name <email>
```

**Types:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation only
- `style:` Code formatting
- `refactor:` Code restructuring
- `test:` Adding tests
- `chore:` Maintenance

## 🏗️ Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR-USERNAME/collectong-checkout-helper.git
cd collectong-checkout-helper

# Install dependencies
pip install -r Collectong_Bot/requirements.txt

# Run the application
python run.py

# Run tests (when implemented)
pytest tests/
```

## 🧪 Testing

Before submitting:

1. **Manual testing**
   - Test your changes with the actual application
   - Try different configurations
   - Test error cases

2. **Check for regressions**
   - Ensure existing features still work
   - Test on different OS if possible

3. **Review security**
   - No hardcoded credentials
   - No exposed API keys
   - Follow SECURITY_CHECKLIST.md

## 📚 Documentation

If you add a feature:
- Update README.md if user-facing
- Add to CHANGELOG.md
- Update relevant guides
- Add inline code comments
- Consider adding to DEVELOPER_GUIDE.md

## 🎨 Adding New Features

**Major features** (auto-checkout for new payment method):
1. Open an issue first to discuss
2. Get feedback before coding
3. Follow the architecture in ARCHITECTURE.md
4. Add comprehensive documentation

**Minor features** (small improvements):
- Can directly create a PR
- Still add documentation
- Keep it focused

## ❓ Questions?

- Open a discussion in [Discussions](../../discussions)
- Ask in an issue
- Check existing documentation first

## 🙏 Thank You!

Every contribution, no matter how small, is valuable. Whether it's:
- Reporting a bug
- Fixing a typo
- Adding a feature
- Improving documentation

**You're helping make Collectong Bot better for everyone!**

---

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

See [LICENSE](LICENSE) for details.
