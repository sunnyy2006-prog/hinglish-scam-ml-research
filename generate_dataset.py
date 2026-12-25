"""Generate a labelled Hinglish SMS/WhatsApp dataset: scam vs genuine.

IMPORTANT (honesty note): this is a SYNTHETIC dataset built from templates
modelled on real Indian scam patterns (UPI cashback, KYC, digital arrest,
lottery, part-time job, electricity disconnect, parcel/customs) and genuine
bank/service alerts. It is NOT collected from real users. Results on it show
methodology, not real-world accuracy. See README limitations.
"""
import csv, random, os

random.seed(42)

banks = ["SBI", "HDFC Bank", "ICICI Bank", "PNB", "Axis Bank", "Kotak", "Bank of Baroda"]
amounts = ["500", "1,000", "2,500", "5,000", "9,999", "15,000", "50,000", "1,00,000", "299", "750"]
names = ["Rahul", "Priya", "Amit", "Sneha", "Vikash", "Pooja", "Rohit", "Anjali", "Karan", "Neha"]
links = ["bit.ly/claim-now", "tinyurl.com/verify-kyc", "sbi-verify.xyz", "hdfc-update.top",
         "claimprize.click", "kyc-update.in-verify.com", "upi-reward.xyz"]
phones = ["98765XXXXX", "91234XXXXX", "80012XXXXX", "70098XXXXX"]
dates = ["aaj", "kal tak", "24 ghante me", "2 ghante me", "turant", "abhi"]

scam_templates = [
    "Congratulations {name}! Aapne Rs {amt} cashback jeeta hai. Claim karne ke liye {link} par click karein aur UPI PIN dalein.",
    "Dear customer, aapka {bank} account band ho jayega. {date} KYC update karein: {link}",
    "Main CBI officer bol raha hu. Aapke naam par parcel me illegal items mile hain. Turant call karein varna arrest warrant niklega.",
    "Bijli vibhag: aapka connection {date} kaat diya jayega. Bill Rs {amt} turant is number par pay karein {phone}",
    "Part time job: ghar baithe roz Rs {amt} kamao, sirf YouTube video like karna hai. Join karne ke liye Rs 500 registration fee bhejein.",
    "Aapki lottery lagi hai Rs {amt}! Prize claim karne ke liye pehle processing fee Rs 999 bhejein.",
    "Sir main bank se bol raha hu, aapke account me problem hai. OTP bataiye jo abhi SMS par aaya hai, hum fix kar denge.",
    "QR code scan karke Rs {amt} receive karein. Scan karte hi paisa aapke account me aa jayega, PIN dalna padega confirm karne ke liye.",
    "Customs department: aapka parcel ruka hai, Rs {amt} duty pay karein {link} par varna parcel jabt ho jayega.",
    "Investment offer: Rs {amt} lagao aur 7 din me double paisa pao, guaranteed return. Abhi join karein {link}",
    "Aapka SIM band hone wala hai. eSIM upgrade ke liye OTP share karein jo abhi aaya hai.",
    "Dear {name}, aapke credit card par Rs {amt} ka reward points expire ho rahe hain. Redeem karein: {link}",
    "Police station se call hai, aapke bete ko arrest kiya hai. Rs {amt} bhejo to chhod denge, kisi ko mat batana.",
    "Work from home data entry job, salary Rs {amt} mahina. Laptop ke liye security deposit Rs 2,000 bhejein.",
    "Aapka PAN card deactivate ho jayega. {date} update karein {link} par apni details bharein.",
    "Free iPhone jeetne ka mauka! Sirf delivery charge Rs 299 pay karein {link}",
    "Bank account rent par chahiye, mahine ke Rs {amt} milenge. Apna account number aur ATM card bhej dijiye.",
    "Aapke Aadhaar par loan approve ho gaya hai Rs {amt}. Amount paane ke liye pehle file charge bhejein.",
    "Gas subsidy Rs {amt} aapke account me bhejni hai. Bank details aur OTP confirm karein.",
    "Sir aapka courier deliver nahi ho paya, address confirm karne ke liye {link} par Rs 25 pay karein.",
]

genuine_templates = [
    "Dear customer, aapke {bank} account me Rs {amt} credit hue hain. Balance check karne ke liye bank app use karein.",
    "Rs {amt} debited from your {bank} account via UPI. Agar aapne nahi kiya to turant bank ko call karein.",
    "Aapka OTP hai 482913. Ye kisi ke saath share na karein. Bank kabhi OTP nahi mangta.",
    "Reminder: aapka bijli bill Rs {amt} due hai. Payment official app ya website se karein.",
    "{name}, aapka order ship ho gaya hai. Delivery {date} tak expected hai. Track app me karein.",
    "Aapki train ticket confirm hai, PNR details IRCTC app me dekhein. Yatra shubh ho.",
    "Dear customer, aapke fixed deposit par interest Rs {amt} credit hua hai. -{bank}",
    "Aapka appointment kal subah 10 baje confirm hai. Clinic par samay par pahunchein.",
    "Salary Rs {amt} aapke account me credit ho gayi hai.",
    "Aapka mobile recharge safal raha. Validity 28 din hai. Dhanyavaad.",
    "{bank}: aapke account ka statement email par bhej diya gaya hai.",
    "Aapki EMI Rs {amt} {date} ko account se kategi. Balance maintain rakhein.",
    "OTP for login: 731204. Do not share this code with anyone.",
    "Aapka parcel out for delivery hai. Delivery boy {date} aayega, OTP share karne ki zaroorat nahi hai.",
    "Dear {name}, aapki fees receipt generate ho gayi hai. College portal se download karein.",
    "Gas cylinder booking confirm hai. Delivery 2-3 din me hogi.",
    "Aapke account me minimum balance se kam hai. Kripya balance maintain karein. -{bank}",
    "Interview schedule: kal 11 baje video call par. Joining link email par bheja gaya hai.",
    "Aapka exam admit card website par uplabdh hai. Roll number se download karein.",
    "Payment successful: Rs {amt} paid to electricity board via official app.",
]

def fill(t):
    return t.format(name=random.choice(names), bank=random.choice(banks),
                    amt=random.choice(amounts), link=random.choice(links),
                    phone=random.choice(phones), date=random.choice(dates))

rows = []
for _ in range(400):
    i = random.randrange(len(scam_templates)); rows.append((fill(scam_templates[i]), 1, f"scam_{i}"))
for _ in range(400):
    i = random.randrange(len(genuine_templates)); rows.append((fill(genuine_templates[i]), 0, f"genuine_{i}"))
random.shuffle(rows)

os.makedirs("data", exist_ok=True)
with open("data/hinglish_sms_dataset.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["message", "label", "template_id"])  # 1 = scam, 0 = genuine
    w.writerows(rows)
print(f"Wrote {len(rows)} rows (400 scam, 400 genuine) to data/hinglish_sms_dataset.csv")
