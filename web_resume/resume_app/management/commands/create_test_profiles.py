from django.contrib.auth import get_user_model
from web_resume.resume_app.models import (
    Profile, TestimonialsItem, Sections, HeroSection, AboutSection, 
    FactsSection, FactItem, SkillsHeader, SkillsSection, ResumeHeaderText,
    ResumeHeaderItem, ResumeItems, ServicesHeader, ServicesItem,
    TestimonialsHeaderText, ContactSection, Notification
)
from django.utils import timezone
from datetime import date

User = get_user_model()

# 1. Create 4 users
u1 = User.objects.create_user(email='nino@example.com', password='password123')
u2 = User.objects.create_user(email='dato@example.com', password='password123')
u3 = User.objects.create_user(email='mari@example.com', password='password123')
u4 = User.objects.create_user(email='giorgi@example.com', password='password123')

# 2. Create their profiles with Georgian names (in Latin script)
p1 = Profile.objects.create(
    user=u1, 
    first_name='Nino', 
    last_name='Gelashvili', 
    specialization='UI/UX Designer', 
    status='freelancing',
    twitter='https://twitter.com/nino',
    facebook='https://facebook.com/nino',
    instagram='https://instagram.com/nino',
    linkedin='https://linkedin.com/in/nino',
    github='https://github.com/nino',
    is_demo_profile=True,
)
p2 = Profile.objects.create(
    user=u2, 
    first_name='Davit', 
    last_name='Khositashvili', 
    specialization='Backend Developer', 
    status='working_now',
    twitter='https://twitter.com/dato',
    linkedin='https://linkedin.com/in/dato',
    github='https://github.com/dato',
    is_demo_profile=True,
)
p3 = Profile.objects.create(
    user=u3, 
    first_name='Mariam', 
    last_name='Japaridze', 
    specialization='Product Manager', 
    status='open_to_work',
    linkedin='https://linkedin.com/in/mari',
    github='https://github.com/mari',
    is_demo_profile=True,
)
p4 = Profile.objects.create(
    user=u4, 
    first_name='Giorgi', 
    last_name='Kakabadze', 
    specialization='Data Scientist', 
    status='student',
    twitter='https://twitter.com/giorgi',
    github='https://github.com/giorgi',
    is_demo_profile=True,
)

# 3. Make them follow each other
p1.following.add(p2, p3)
p2.following.add(p1, p4)
p3.following.add(p1)
p4.following.add(p1, p2, p3)

# 4. Create Sections for each profile
s1 = Sections.objects.create(profile=p1)
s2 = Sections.objects.create(profile=p2)
s3 = Sections.objects.create(profile=p3)
s4 = Sections.objects.create(profile=p4)

# 5. Create Hero Sections
HeroSection.objects.create(profile=p1, text="UI/UX Designer")
HeroSection.objects.create(profile=p1, text="Frontend Developer")

HeroSection.objects.create(profile=p2, text="Python Software Engineer")
HeroSection.objects.create(profile=p2, text="Django Developer")

HeroSection.objects.create(profile=p3, text="Product Manager")
HeroSection.objects.create(profile=p3, text="Team Leader")

HeroSection.objects.create(profile=p4, text="Data Scientist")
HeroSection.objects.create(profile=p4, text="Machine Learning Engineer")

# 6. Create About Sections
AboutSection.objects.create(
    profile=p1,
    header_title="UI/UX Designer & Frontend Developer",
    header_text="I design beautiful digital experiences that users love",
    content_text="With 5 years of experience in UI/UX design, I create intuitive interfaces that solve real user problems.",
    birth_date=date(1990, 5, 15),
    age=33,
    degree="Bachelor in Design",
    hobbies="Painting, Photography, Hiking",
    languages="English, Georgian, Russian",
    motto="Design is not just what it looks like, it's how it works"
)

AboutSection.objects.create(
    profile=p2,
    header_title="Backend Developer",
    header_text="Building robust and scalable backend systems",
    content_text="Specialized in Python/Django with 7 years of experience building APIs and microservices.",
    birth_date=date(1988, 8, 22),
    age=35,
    degree="Master in Computer Science",
    hobbies="Chess, Reading, Cycling",
    languages="English, Georgian",
    motto="Write code that humans can understand"
)

AboutSection.objects.create(
    profile=p3,
    header_title="Product Manager",
    header_text="Turning ideas into successful products",
    content_text="Product leader with experience in agile methodologies and user-centered design.",
    birth_date=date(1992, 3, 10),
    age=31,
    degree="MBA",
    hobbies="Traveling, Cooking, Photography",
    languages="English, Georgian, French",
    motto="The best products solve real problems"
)

AboutSection.objects.create(
    profile=p4,
    header_title="Data Scientist",
    header_text="Extracting insights from complex data",
    content_text="Passionate about machine learning and data visualization to drive business decisions.",
    birth_date=date(1995, 11, 5),
    age=28,
    degree="PhD in Data Science",
    hobbies="Chess, Math Puzzles, Swimming",
    languages="English, Georgian, German",
    motto="Data tells a story - you just need to listen"
)

# 7. Create Facts Sections and Fact Items
facts1 = FactsSection.objects.create(profile=p1, about_facts="Some interesting facts about my design career")
FactItem.objects.create(profile=p1, title="Happy Clients", number=42)
FactItem.objects.create(profile=p1, title="Projects", number=78)
FactItem.objects.create(profile=p1, title="Hours Of Support", number=1463)

facts2 = FactsSection.objects.create(profile=p2, about_facts="Key metrics from my development career")
FactItem.objects.create(profile=p2, title="Projects Completed", number=56)
FactItem.objects.create(profile=p2, title="Code Commits", number=4821)
FactItem.objects.create(profile=p2, title="Cups of Coffee", number=999)

facts3 = FactsSection.objects.create(profile=p3, about_facts="Product management achievements")
FactItem.objects.create(profile=p3, title="Products Launched", number=12)
FactItem.objects.create(profile=p3, title="Team Members", number=35)
FactItem.objects.create(profile=p3, title="User Interviews", number=217)

facts4 = FactsSection.objects.create(profile=p4, about_facts="Data science milestones")
FactItem.objects.create(profile=p4, title="Models Trained", number=84)
FactItem.objects.create(profile=p4, title="Datasets Analyzed", number=156)
FactItem.objects.create(profile=p4, title="Research Papers", number=7)

# 8. Create Skills Headers and Skills
SkillsHeader.objects.create(profile=p1, text="My technical skills and design tools")
SkillsSection.objects.create(profile=p1, name="Figma", level=95)
SkillsSection.objects.create(profile=p1, name="Adobe XD", level=90)
SkillsSection.objects.create(profile=p1, name="HTML/CSS", level=85)
SkillsSection.objects.create(profile=p1, name="JavaScript", level=75)

SkillsHeader.objects.create(profile=p2, text="My programming languages and frameworks")
SkillsSection.objects.create(profile=p2, name="Python", level=98)
SkillsSection.objects.create(profile=p2, name="Django", level=95)
SkillsSection.objects.create(profile=p2, name="PostgreSQL", level=90)
SkillsSection.objects.create(profile=p2, name="Docker", level=85)

SkillsHeader.objects.create(profile=p3, text="My product management skills")
SkillsSection.objects.create(profile=p3, name="Product Strategy", level=90)
SkillsSection.objects.create(profile=p3, name="Agile Methodologies", level=95)
SkillsSection.objects.create(profile=p3, name="User Research", level=85)
SkillsSection.objects.create(profile=p3, name="Data Analysis", level=80)

SkillsHeader.objects.create(profile=p4, text="My data science toolkit")
SkillsSection.objects.create(profile=p4, name="Python", level=95)
SkillsSection.objects.create(profile=p4, name="TensorFlow", level=90)
SkillsSection.objects.create(profile=p4, name="SQL", level=85)
SkillsSection.objects.create(profile=p4, name="Data Visualization", level=88)

# 9. Create Resume Headers and Items
# Nino's Resume
resume_header1 = ResumeHeaderText.objects.create(profile=p1, header_text="My design career journey")
resume_item1 = ResumeHeaderItem.objects.create(profile=p1, header_text="Education")
ResumeItems.objects.create(
    resume_item=resume_item1,
    content_title="Bachelor in Design",
    date_range="2008 - 2012",
    text="Tbilisi State Academy of Arts, specialized in Graphic Design"
)

resume_item2 = ResumeHeaderItem.objects.create(profile=p1, header_text="Experience")
ResumeItems.objects.create(
    resume_item=resume_item2,
    content_title="UI/UX Designer at DesignStudio",
    date_range="2018 - Present",
    text="Leading design projects for international clients"
)

# Davit's Resume
resume_header2 = ResumeHeaderText.objects.create(profile=p2, header_text="My development career")
resume_item3 = ResumeHeaderItem.objects.create(profile=p2, header_text="Education")
ResumeItems.objects.create(
    resume_item=resume_item3,
    content_title="Master in Computer Science",
    date_range="2010 - 2014",
    text="Tbilisi State University, specialized in Software Engineering"
)
ResumeItems.objects.create(
    resume_item=resume_item3,
    content_title="Bachelor in Computer Science",
    date_range="2006 - 2010",
    text="Same university, foundational studies"
)
resume_item4 = ResumeHeaderItem.objects.create(profile=p2, header_text="Experience")
ResumeItems.objects.create(
    resume_item=resume_item4,
    content_title="Senior Backend Developer at TechSolutions",
    date_range="2018 - Present",
    text="Building scalable backend systems for enterprise clients"
)

# Giorgi's Resume (Data Scientist)
resume_header4 = ResumeHeaderText.objects.create(profile=p4, header_text="My data science career")
resume_item7 = ResumeHeaderItem.objects.create(profile=p4, header_text="Education")
ResumeItems.objects.create(
    resume_item=resume_item7,
    content_title="PhD in Data Science",
    date_range="2014 - 2018",
    text="Tbilisi Technical University, specialized in Machine Learning"
)
resume_item8 = ResumeHeaderItem.objects.create(profile=p4, header_text="Experience")
ResumeItems.objects.create(
    resume_item=resume_item8,
    content_title="Data Scientist at DataInsights",
    date_range="2019 - Present",
    text="Developing machine learning models and data analysis pipelines"
)

# Mariam's Resume (Product Manager)
resume_header3 = ResumeHeaderText.objects.create(profile=p3, header_text="My product management journey")
resume_item5 = ResumeHeaderItem.objects.create(profile=p3, header_text="Education")
ResumeItems.objects.create(
    resume_item=resume_item5,
    content_title="MBA in Business Administration",
    date_range="2011 - 2013",
    text="Tbilisi State University, specialized in Product Management"
)
resume_item6 = ResumeHeaderItem.objects.create(profile=p3, header_text="Experience")
ResumeItems.objects.create(
    resume_item=resume_item6,
    content_title="Product Manager at ProductLabs",
    date_range="2017 - Present",
    text="Leading product development teams and strategy"
)



# 10. Create Services for all profiles

# Nino's Services (UI/UX Designer)
ServicesHeader.objects.create(profile=p1, header_text="Design services I offer")
ServicesItem.objects.create(
    profile=p1,
    title="UI/UX Design",
    content="Creating beautiful and functional user interfaces",
    icon="bi bi-brightness-high"
)
ServicesItem.objects.create(
    profile=p1,
    title="Prototyping",
    content="Interactive prototypes to test ideas quickly",
    icon="bi bi-card-checklist"
)
ServicesItem.objects.create(
    profile=p1,
    title="User Research",
    content="Understanding user needs through interviews and testing",
    icon="bi bi-people"
)

# Davit's Services (Backend Developer)
ServicesHeader.objects.create(profile=p2, header_text="Development services")
ServicesItem.objects.create(
    profile=p2,
    title="API Development",
    content="RESTful APIs for web and mobile applications",
    icon="bi bi-gear"
)
ServicesItem.objects.create(
    profile=p2,
    title="System Architecture",
    content="Designing scalable backend architectures",
    icon="bi bi-binoculars"
)
ServicesItem.objects.create(
    profile=p2,
    title="Database Design",
    content="Optimized database schemas and queries",
    icon="bi bi-database"
)

# Mariam's Services (Product Manager)
ServicesHeader.objects.create(profile=p3, header_text="Product management services")
ServicesItem.objects.create(
    profile=p3,
    title="Product Strategy",
    content="Developing roadmaps and long-term vision",
    icon="bi bi-bar-chart"
)
ServicesItem.objects.create(
    profile=p3,
    title="Agile Coaching",
    content="Implementing efficient development processes",
    icon="bi bi-speedometer2"
)
ServicesItem.objects.create(
    profile=p3,
    title="Market Research",
    content="Analyzing competitors and market trends",
    icon="bi bi-search"
)

# Giorgi's Services (Data Scientist)
ServicesHeader.objects.create(profile=p4, header_text="Data science services")
ServicesItem.objects.create(
    profile=p4,
    title="Predictive Modeling",
    content="Building machine learning models for forecasting",
    icon="bi bi-graph-up"
)
ServicesItem.objects.create(
    profile=p4,
    title="Data Analysis",
    content="Extracting insights from complex datasets",
    icon="bi bi-table"
)
ServicesItem.objects.create(
    profile=p4,
    title="Data Visualization",
    content="Creating clear and impactful data presentations",
    icon="bi bi-pie-chart"
)



# 11. Create Testimonials Headers and Items
TestimonialsHeaderText.objects.create(profile=p1, text="What clients say about my work")
TestimonialsHeaderText.objects.create(profile=p2, text="Feedback from colleagues")
TestimonialsHeaderText.objects.create(profile=p3, text="Testimonials from team members")
TestimonialsHeaderText.objects.create(profile=p4, text="What people say about my work")

# Davit writes for Nino
t1 = TestimonialsItem.objects.create(
    owner_profile=p1,
    maker_profile=p2,
    maker_full_name="Davit Khositashvili",
    maker_specialization="Backend Developer",
    maker_text="Nino is a talented designer who brings elegance and usability to every project.",
    visibility=True
)

# Mariam writes for Nino (2nd testimonial)
t5 = TestimonialsItem.objects.create(
    owner_profile=p1,
    maker_profile=p3,
    maker_full_name="Mariam Japaridze",
    maker_specialization="Product Manager",
    maker_text="Working with Nino transformed our product's user experience. Her attention to detail is remarkable.",
    visibility=True
)

# Giorgi writes for Nino (3rd testimonial)
t6 = TestimonialsItem.objects.create(
    owner_profile=p1,
    maker_profile=p4,
    maker_full_name="Giorgi Kakabadze",
    maker_specialization="Data Scientist",
    maker_text="Nino's designs improved our user engagement metrics by 40%. She understands both aesthetics and functionality.",
    visibility=True
)

# Mariam writes for Davit
t2 = TestimonialsItem.objects.create(
    owner_profile=p2,
    maker_profile=p3,
    maker_full_name="Mariam Japaridze",
    maker_specialization="Product Manager",
    maker_text="Working with Davit was a great experience — he solves problems fast and clean.",
    visibility=True
)

# Giorgi writes for Mariam
t3 = TestimonialsItem.objects.create(
    owner_profile=p3,
    maker_profile=p4,
    maker_full_name="Giorgi Kakabadze",
    maker_specialization="Data Scientist",
    maker_text="Mariam has great communication and leadership skills. She keeps the team aligned and productive.",
    visibility=True
)

# Nino writes for Giorgi
t4 = TestimonialsItem.objects.create(
    owner_profile=p4,
    maker_profile=p1,
    maker_full_name="Nino Gelashvili",
    maker_specialization="UI/UX Designer",
    maker_text="Giorgi is incredibly insightful with data and helped us improve key metrics significantly.",
    visibility=True
)

# 12. Create Contact Sections
ContactSection.objects.create(
    profile=p1,
    location="Tbilisi, Georgia",
    email="nino@example.com",
    phone="+995 555 123456"
)
ContactSection.objects.create(
    profile=p2,
    location="Batumi, Georgia",
    email="dato@example.com",
    phone="+995 555 654321"
)
ContactSection.objects.create(
    profile=p3,
    location="Kutaisi, Georgia",
    email="mari@example.com",
    phone="+995 555 112233"
)
ContactSection.objects.create(
    profile=p4,
    location="Tbilisi, Georgia",
    email="giorgi@example.com",
    phone="+995 555 332211"
)

print("Successfully created 4 test profiles with all related data!")