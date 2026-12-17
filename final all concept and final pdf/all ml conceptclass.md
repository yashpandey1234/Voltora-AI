
model provider openai , google , anthropic 

1.Inference 
is the process of using a trained machine learning model to make predictions on new data.


langchain connects model facing components we still own the product decisions 

i choose langchain for integrations 

SystemMessage = Instructions            SystemMessage tells the AI what it should do and how it should behave.
HumanMessage = Question/input         HumanMessage represents what the user says to the AI.
AIMessage = Answer/output

An AIMessage represents a message produced by the AI/LLM in a conversation. It can contain the model's textual response and, in tool-calling applications, information requesting that a tool be executed.

A ToolMessage represents the output of a tool execution and sends that result back into the conversation so the LLM can use it to generate the final response.

Guardrails = boundaries that control what goes into an AI and what is allowed to come out.

ChatPromptTemplate provides structured, reusable, role-based prompt construction with runtime variable substitution, making it suitable for chat-model workflows rather than simply producing a formatted Python string.

Few-shot prompting is a technique where we give the LLM a few examples of the expected input and output before asking it to solve a new task.

In-Context Learning
       ↓
 ┌─────┼─────────┐
Zero-shot    One-shot    Few-shot
0 examples   1 example   Few examples

pricing of the model ======depends on input tokes and output tokens 

Prompt caching stores reusable portions of an LLM prompt so repeated context does not need to be processed from scratch for every request, helping reduce latency and potentially cost.



question by trainer 

bleu what is stand for use and importance 

perplexity

what is glove models 

tokenization what are token id special classes wrt tokenization ,
4 5 special tokens bos 


llm parameters what is temp top p , top k , minimum length, max token length, 

a model is 70 biloion parameter what is menaing parameter meaning of size of paramenter 
penality presence panaltiy, sequence penality, 


types of prompting prompt ing techniques 
order of structure of systm prompt 
what should i write in begin and middle and end delimtor wrt to prompt 

embedding models embedding vs vector 
dimesion of your embedding vector 
what is meaning of dimesion size if increase the size what happen 
different embedding models atleast 4 to 5 embedding models 


metrics cosine distance, ecludiarain distance , dot product, which is affected by length of vector for which one we normalize dot product 

what is bert model 
bert model 3 4 variations of bert 
what is  cross encoders 

instruction tunned models  and pretrianed/ instrcution tuned model dif between them 
wrt pretained model where we got 3to 4 models 


what is Inference  
 wrt to llm what is onnx 


 variational auto encoders simple diff not depth 

 what is rag what is neccessity of rag 
 haulcination and types of haulcinnation 
 retrieval vector datbase why not sequential databases if we traditional databse 

 ann wrt vector database 

 a brief about hsnw 
 which vecotor 
 chromadb, pincone, pgvector, faiss 

 what is sequence length of embedding model maxium length of wrt embedding model
 metadata wrt to 
 what we include in metadata 

metadata filtering  how they work in langchain , chrimadb

full text search in langchain and chromadb

how do you keep embb incoming data when frequecy of data is very high 
how do keep pipeline 
rag application for frquently generated data 

when rag is more befictional then fine tuning 
peft and lora and qlora 
bm25 algo to keyword and rrf  
rerankers of retrieve chunks 
how do you evaluate your rag application 
precision recall groundness, faitfullness, 
ragas--is for rag depp eval



Agentic rag
basic rag 
agentic rag 
correcrive rag 
hybrid rag
graph rag 
rag prompt 

fast api 
can you defined web server 
how does your frontend comm wth backend 
how do you intercept request in backend why you do that 
what are crosscutting concern  in any application
design a simple backend applcation for muticlass classifiction model which is use by supevison team of constructuoion companay


what are solid pricpal iin softare enginering 
why they exist 
rest api design principal 
headers in yours api request 
why they exist why do we prefix with x 
http status code 
what is data cotract data format contract 

why json is used for data exchange api do we have other format to exchange the data 

diff btw molithic vs microservices backend application 

authentication and authorization, cross cutting concern, diff session based vs token based autiocation
flow of request from frontended and backend 


http methods get put post patch can i do evthying n with get post 
if i do other two put and delete 
diff put and patch 
jwt 


password hassing  
decrypt and pbkdf2 algo diff btw them 


jwt tokes refresh token acess token where they are store where they used and give full flow 
how do we get authentiacted user in fast api or correct user in fastapi 


request and rate limiting and logging in acheved in fastapi 
concept of middle ware the order in which midellware call and cors middleware 
caching use of radiss for caching 

request response cycle or life cycle 

what is befits of fastapi being natively asyncchronous what is befit i get 

function middle ware vs class midleware in fastapi
how do create modular appliction oin fastqpai and expalin routers in fastapi 

lifespan events in fast api 
serailization and deseroialization in your fastapi in applic
pydantic schema why create diff schema for request and response 
sqlalchemy models what is orm what is drwback of using orm atleast 3 and 5 benfits of using orm
what is benfit swagger page how it is genrated automatically, is there json asoctiated if yes where it is stoe 


how you dicument api why i should document my apis 

dependency injection in fastapi 
path parametr query parameter 




















what is objective of your project  very simple 

who are the end user of your project 

what are the diff metrics you to decide 


how many rows of csv files are their purpose of csv files 

timeseries model seaionality trend remea sreeema timee 
what do you predict on time series data 

why time series data we use basic of time series data 
sesonality trend 



What problem does this project solve? who are the end user of your project ? what are the diff metrics you to decide ? What was the actual goal of building it? Layer 4: The AI Assistant (talks to the customer, uses tools) Layer 3: Smart Reading (understands complaints, searches tariff PDFs by meaning) Layer 2: Suspicious-Reading Detector (Machine Learning model) Layer 1: The Core Billing Engine + Web Service (the ground truth: what does this bill actually cost)? In one sentence: MeterMind is a Python-based electricity billing platform with a FastAPI web service, a trained Machine Learning model that flags suspicious meter readings using cost-aware decisions, an NLP+LLM pipeline that reads and understands customer complaints, a RAG system that answers tariff questions only from the correct real document, and a LangGraph-based AI assistant that ties it all together while knowing when to pause for a human. If asked "walk me through the project"? The Technology Stack (everything you used, and why) explain all these in detail and in plane simple english 