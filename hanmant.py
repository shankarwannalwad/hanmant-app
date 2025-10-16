from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return '''
    <html>
        <head><title>Hanmant App</title></head>
        <body style="background-color:green; color:white; text-align:center; font-size:30px;">
            <h1>Hello, Hanmant Wannalwad!</h1>
        </body>
    </html>
    '''

if __name__ == '__main__':
    app.run(debug=True)
