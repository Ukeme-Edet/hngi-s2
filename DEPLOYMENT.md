# Heroku Deployment Guide

This guide will walk you through deploying the String Analyzer Service to Heroku.

## Prerequisites

1. **Heroku Account**: Sign up at [heroku.com](https://signup.heroku.com/)
2. **Heroku CLI**: Install from [devcenter.heroku.com/articles/heroku-cli](https://devcenter.heroku.com/articles/heroku-cli)
3. **Git**: Ensure Git is installed on your system

## Deployment Steps

### 1. Login to Heroku

```bash
heroku login
```

This will open a browser window for authentication.

### 2. Create a New Heroku App

```bash
heroku create your-app-name
```

Or let Heroku generate a random name:

```bash
heroku create
```

### 3. Add PostgreSQL Database

Heroku provides a free PostgreSQL database:

```bash
heroku addons:create heroku-postgresql:essential-0
```

This automatically sets the `DATABASE_URL` environment variable.

### 4. Set Environment Variables (Optional)

If you need additional environment variables:

```bash
heroku config:set API_TITLE="String Analyzer Service"
heroku config:set API_VERSION="1.0.0"
```

### 5. Deploy the Application

Make sure all changes are committed:

```bash
git add .
git commit -m "Prepare for Heroku deployment"
```

Push to Heroku:

```bash
git push heroku main
```

Or if your default branch is `master`:

```bash
git push heroku master
```

### 6. Initialize the Database

The database tables are automatically created when the app starts (see `app/main.py`).

### 7. Open Your App

```bash
heroku open
```

Or visit: `https://your-app-name.herokuapp.com`

### 8. View Logs

To monitor your application:

```bash
heroku logs --tail
```

## Important Files for Heroku

- **Procfile**: Defines the command to run the app
  ```
  web: gunicorn app.main:app --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT
  ```

- **runtime.txt**: Specifies Python version
  ```
  python-3.13.0
  ```

- **requirements.txt**: Lists all Python dependencies

## API Documentation

Once deployed, visit these endpoints:

- **Interactive API Docs**: `https://your-app-name.herokuapp.com/docs`
- **Alternative Docs**: `https://your-app-name.herokuapp.com/redoc`
- **Health Check**: `https://your-app-name.herokuapp.com/`

## Testing Your Deployment

Test the API with curl:

```bash
# Create a string
curl -X POST https://your-app-name.herokuapp.com/strings \
  -H "Content-Type: application/json" \
  -d '{"value": "hello world"}'

# Get all strings
curl https://your-app-name.herokuapp.com/strings

# Get specific string
curl https://your-app-name.herokuapp.com/strings/hello%20world
```

## Configuration Details

### Database

- **Local Development**: Uses SQLite (`strings.db`)
- **Heroku Production**: Automatically uses PostgreSQL via `DATABASE_URL`
- The app automatically detects and handles both database types

### Environment Variables

Check current config:

```bash
heroku config
```

Update variables:

```bash
heroku config:set VARIABLE_NAME=value
```

### Scaling

By default, Heroku runs one web dyno. To scale:

```bash
# Scale up
heroku ps:scale web=2

# Scale down
heroku ps:scale web=1
```

## Troubleshooting

### View Logs

```bash
heroku logs --tail
```

### Check Dyno Status

```bash
heroku ps
```

### Restart the App

```bash
heroku restart
```

### Access Heroku Bash

```bash
heroku run bash
```

### Database Issues

Check database connection:

```bash
heroku pg:info
```

Reset database (⚠️ deletes all data):

```bash
heroku pg:reset DATABASE_URL
```

### Common Issues

1. **App doesn't start**: Check logs with `heroku logs --tail`
2. **Database errors**: Verify `DATABASE_URL` is set: `heroku config:get DATABASE_URL`
3. **Port binding issues**: Heroku automatically sets `$PORT`, ensure your `Procfile` uses it
4. **Build failures**: Check `requirements.txt` for incompatible packages

## Updating Your App

After making changes:

```bash
git add .
git commit -m "Your update message"
git push heroku main
```

The app automatically restarts with the new code.

## Cost

- **Free Tier**: Heroku Eco dynos ($5/month for 1000 dyno hours)
- **Database**: Essential-0 plan (free tier available)
- Check [Heroku pricing](https://www.heroku.com/pricing) for current details

## Additional Resources

- [Heroku Python Documentation](https://devcenter.heroku.com/articles/getting-started-with-python)
- [Heroku PostgreSQL](https://devcenter.heroku.com/articles/heroku-postgresql)
- [FastAPI Deployment Guide](https://fastapi.tiangolo.com/deployment/)

## Security Best Practices

1. Never commit `.env` files with secrets
2. Use Heroku config vars for sensitive data
3. Enable HTTPS (Heroku provides this automatically)
4. Consider adding rate limiting for production
5. Regularly update dependencies

## Monitoring

Monitor your app's performance:

```bash
heroku logs --tail
heroku ps
heroku pg:info
```

Consider adding application monitoring services like:
- New Relic
- Datadog
- Sentry (for error tracking)

---

**Need help?** Open an issue or check the [Heroku Support](https://help.heroku.com/)
