from flask import Flask,render_template,url_for ,request,jsonify
app = Flask(__name__)



from openai import OpenAI
import os
from dotenv  import load_dotenv
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
client =OpenAI(api_key=api_key)
import markdown
import base64

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/ask',methods=['POST'])
def ask():
        question =  request.form.get("question")
       
        response = client.responses.create(
                model="gpt-5.4",
                input=[
                    {"role":"system","content":"Act like as assistant"},
                    {"role":"user","content":question}
                ],
                temperature=0.7,
                max_output_tokens=512
            )
        answer =response.output_text.strip()
        answer = markdown.markdown(answer)
        return jsonify({'answer':answer}), 200

@app.route('/summarize', methods=['POST'])
           
def summarize():
        prompt = request.form.get("emailsummarize")
        response = client.responses.create(
            model="gpt-5.4",
            input=[
                {"role":"system","content":"Act like as export Email asistant"},
                {"role":"user","content":prompt}
            ],
            temperature=0.7,
            max_output_tokens=512
        )
        summary = response.output_text.strip()
        summary = markdown.markdown(summary)
        return jsonify({"summary":summary}),200



SECRET_IMAGE_CODE = "raju_mania"
@app.route('/image',methods =["POST","GET"])
def image():
    
    if request.method == "GET":
         code = request.args.get("code")

         if code == SECRET_IMAGE_CODE:
          return render_template("image.html")
         else:
            return render_template("image_lock.html")
         
    prompt = request.form.get("prompt")
    response=client.responses.create(
    model="gpt-5",
    input=prompt,
    tools=[{"type":"image_generation"}]
    )

    image_data=[
       output.result
       for output in response.output
       if output.type == "image_generation_call"
    ]

# Decode and store image in file
    if image_data:
       image_base64=image_data[0]
       return jsonify({"image":image_base64}),200
    return jsonify({"error":"Image generation failed"}),500





if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))