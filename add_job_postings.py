from web_app import create_app, db
from web_app.models import Company, JobListing, User
import random

app = create_app()
with app.app_context():
    # Get all companies and users
    companies = Company.query.all()
    users = User.query.all()

    if not users:
        # Create a demo user if none exist
        demo_user = User(email='demo@example.com')
        demo_user.set_password('password', db)
        db.session.add(demo_user)
        db.session.commit()
        users = [demo_user]

    # Professional job titles by category
    job_titles = {
        'technology': [
            'Senior Software Engineer', 'Full Stack Developer', 'DevOps Engineer',
            'Data Scientist', 'Machine Learning Engineer', 'Cloud Architect',
            'Security Engineer', 'QA Automation Engineer', 'Technical Lead',
            'Solutions Architect', 'Database Administrator', 'System Administrator'
        ],
        'business': [
            'Product Manager', 'Business Analyst', 'Project Manager',
            'Data Analyst', 'Financial Analyst', 'Marketing Manager',
            'Operations Manager', 'Strategy Consultant', 'Business Development Manager'
        ],
        'design': [
            'UX/UI Designer', 'Product Designer', 'Graphic Designer',
            'Design System Lead', 'Creative Director', 'Visual Designer'
        ],
        'management': [
            'Engineering Manager', 'Technical Program Manager', 'VP of Engineering',
            'Director of Product', 'Chief Technology Officer', 'Head of Design'
        ]
    }

    # Professional locations
    locations = [
        'Bangalore, Karnataka', 'Mumbai, Maharashtra', 'Delhi, NCR', 'Hyderabad, Telangana',
        'Chennai, Tamil Nadu', 'Pune, Maharashtra', 'Gurgaon, Haryana', 'Noida, Uttar Pradesh',
        'Ahmedabad, Gujarat', 'Kolkata, West Bengal', 'Remote', 'Hybrid (Bangalore)',
        'Hybrid (Mumbai)', 'Hybrid (Delhi)', 'Work from Home'
    ]

    # Salary ranges by experience level
    salary_ranges = {
        'entry': (4, 8),      # 4-8 LPA
        'mid': (8, 15),       # 8-15 LPA
        'senior': (15, 25),   # 15-25 LPA
        'lead': (20, 35),     # 20-35 LPA
        'manager': (25, 45),  # 25-45 LPA
        'director': (40, 70)  # 40-70 LPA
    }

    # Professional job descriptions
    job_descriptions = [
        "We are looking for a talented {title} to join our growing team. You will be responsible for {responsibilities}. The ideal candidate should have {requirements}.",

        "Join our innovative company as a {title}! In this role, you will {responsibilities}. We are seeking candidates with {requirements}.",

        "Exciting opportunity for a {title} position! You will work on cutting-edge projects involving {responsibilities}. Candidates should have {requirements}.",

        "We are seeking an experienced {title} to lead our {domain} initiatives. Responsibilities include {responsibilities}. Requirements: {requirements}.",

        "Be part of our dynamic team as a {title}. You will collaborate with cross-functional teams to {responsibilities}. Ideal candidates have {requirements}."
    ]

    # Job responsibilities by category
    responsibilities = {
        'technology': [
            "designing and developing scalable software solutions",
            "collaborating with product teams to deliver high-quality features",
            "optimizing application performance and maintaining code quality",
            "implementing best practices for software development and deployment",
            "working with modern technologies and frameworks"
        ],
        'business': [
            "analyzing business requirements and creating actionable insights",
            "managing stakeholder relationships and driving project delivery",
            "developing strategies for business growth and optimization",
            "creating reports and presentations for executive leadership",
            "implementing data-driven solutions for business challenges"
        ],
        'design': [
            "creating intuitive user experiences and beautiful interfaces",
            "collaborating with product and engineering teams on design solutions",
            "conducting user research and usability testing",
            "maintaining design systems and brand consistency",
            "creating wireframes, prototypes, and high-fidelity designs"
        ],
        'management': [
            "leading cross-functional teams and managing project timelines",
            "mentoring team members and fostering professional development",
            "collaborating with stakeholders to define product strategy",
            "overseeing technical architecture and system design",
            "driving innovation and implementing best practices"
        ]
    }

    # Requirements by experience level
    requirements = {
        'entry': "1-3 years of relevant experience, Bachelor's degree in relevant field, strong problem-solving skills",
        'mid': "3-5 years of experience in relevant role, Bachelor's/Master's degree, excellent communication skills",
        'senior': "5-8 years of experience, proven track record of delivery, leadership experience preferred",
        'lead': "7+ years of experience, technical leadership experience, strong mentoring skills",
        'manager': "8+ years of experience, people management experience, strategic thinking",
        'director': "10+ years of experience, executive leadership, business acumen"
    }

    added_jobs = 0

    for company in companies:
        # Check existing jobs for this company
        existing_jobs = JobListing.query.filter_by(company=company.name).count()

        # Add 2-4 professional jobs per company if they have fewer than 3
        jobs_to_add = max(0, random.randint(2, 4) - existing_jobs)

        if jobs_to_add > 0:
            # Select random job categories for this company
            categories = list(job_titles.keys())
            selected_categories = random.sample(categories, min(len(categories), jobs_to_add))

            for category in selected_categories:
                # Select random job title from category
                title = random.choice(job_titles[category])

                # Determine experience level from title
                if 'Senior' in title or 'Lead' in title:
                    exp_level = 'senior'
                elif 'Manager' in title or 'Director' in title or 'VP' in title or 'Chief' in title or 'Head' in title:
                    exp_level = 'manager'
                elif 'Architect' in title or 'Principal' in title:
                    exp_level = 'lead'
                else:
                    exp_level = random.choice(['entry', 'mid', 'senior'])

                # Generate salary
                min_salary, max_salary = salary_ranges[exp_level]
                salary = round(random.uniform(min_salary, max_salary), 1)

                # Select location
                location = random.choice(locations)

                # Generate description
                desc_template = random.choice(job_descriptions)
                resp_text = random.choice(responsibilities[category])
                req_text = requirements[exp_level]

                description = desc_template.format(
                    title=title,
                    responsibilities=resp_text,
                    requirements=req_text,
                    domain=category
                )

                # Select random user as poster (simulate company posting)
                poster = random.choice(users)

                # Check for duplicates
                existing = JobListing.query.filter_by(
                    title=title,
                    company=company.name,
                    location=location
                ).first()

                if not existing:
                    job = JobListing(
                        title=title,
                        company=company.name,
                        location=location,
                        salary=salary,
                        description=description,
                        user_id=poster.id
                    )

                    db.session.add(job)
                    added_jobs += 1

    if added_jobs > 0:
        db.session.commit()
        print(f"Successfully added {added_jobs} professional job postings across {len(companies)} companies!")
        print("Jobs include realistic titles, salaries, locations, and professional descriptions.")
    else:
        print("No additional jobs needed - companies already have sufficient job postings.")