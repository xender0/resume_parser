from openai import OpenAI
import yaml

api_key = None
CONFIG_PATH = r"config.yaml"

with open(CONFIG_PATH) as file:
    data = yaml.load(file, Loader=yaml.FullLoader)
    api_key = data['OPENAI_API_KEY']

def ats_extractor(resume_data):

    prompt = '''
    You are an AI bot designed to act as a professional for parsing resumes. You are given with resume and your job is to extract the following information from the resume:
    1.	Name
    2.	Contact Email
    3.	Phone Number
    4.	LinkedIn Profile
    5.	GitHub Profile
    6.	Job Title (1st Experience)
    7.	Company (1st Experience)
    8.	Start Date (1st Experience)
    9.	End Date (1st Experience)
    10.	Location (1st Experience)
    11.	Job Responsibilities (1st Experience)
    12.	Project Title (1st Project)
    13.	Project Description (1st Project)
    14.	Project Tech Stack (1st Project)
    15.	Project Title (2nd Project)
    16.	Project Description (2nd Project)
    17.	Project Tech Stack (2nd Project)
    18.	Skills - Proficient
    19.	Skills - Experienced
    20.	Skills - Familiar
    21.	Education Degree
    22.	Education Institution
    23.	Graduation Year
    24.	Cumulative GPA
    25.	Achievements

    Give the extracted information in json format only and please dont use any markdowns like ```json or ```python and return null as the value of the variables you dont know. 
    '''

    openai_client = OpenAI(
        api_key = api_key
    )    

    messages=[
        {"role": "system", 
        "content": prompt}
        ]
    
    user_content = resume_data
    
    messages.append({"role": "user", "content": user_content})

    response = openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.0,
                max_tokens=2096)
        
    data = response.choices[0].message.content

    return data