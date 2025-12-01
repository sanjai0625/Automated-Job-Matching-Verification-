from . import create_app


# We keep a tiny entry-point here that uses the application factory.
app = create_app('web_app.config.Config')


if __name__ == '__main__':
    # Delegates to the factory and runs the development server.
    # For production, use a WSGI server such as gunicorn or uWSGI.
    app.run(host='0.0.0.0', port=5000)