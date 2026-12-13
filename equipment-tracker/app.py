from flask import Flask
from backend.routes import main_bp
from backend.config import get_local_ip

app = Flask(__name__)
app.register_blueprint(main_bp)

if __name__ == "__main__":
    local_ip = get_local_ip()
   
    print(f" Laptop URL : http://127.0.0.1:5000")
    print(f" Mobile QR  : http://{local_ip}:5000")
  
    app.run(host="0.0.0.0", port=5000, debug=True)
