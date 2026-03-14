from flask import Flask, render_template, request, redirect, url_for, flash, session
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'atm_secret_key_for_flash_messages'

accounts = {}
global_history = [] # เก็บประวัติการทำรายการรวมทั้งระบบ

@app.route('/set_lang/<lang>')
def set_lang(lang):
    session['lang'] = lang
    return redirect(request.referrer or url_for('index'))

@app.route('/')
def index():
    total_system_balance = sum(acc['balance'] for acc in accounts.values())
    return render_template('index.html', accounts=accounts, total_system_balance=total_system_balance)

@app.route('/create', methods=['GET', 'POST'])
def create_account():
    lang = session.get('lang', 'th')
    if request.method == 'POST':
        acc_num = request.form.get('account_number')
        username = request.form.get('username')
        initial_balance = float(request.form.get('balance', 0))

        if acc_num in accounts:
            msg = 'Account number already exists!' if lang == 'en' else '⚠️ หมายเลขบัญชีนี้มีอยู่ในระบบแล้ว!'
            flash(msg, 'danger')
        else:
            accounts[acc_num] = {
                'account_number': str(acc_num),
                'username': str(username),
                'balance': initial_balance,
                'history': []
            }
            if initial_balance > 0:
                now_time = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                record = {'time': now_time, 'account': acc_num, 'username': username, 'type': 'deposit', 'amount': initial_balance}
                accounts[acc_num]['history'].insert(0, record)
                global_history.insert(0, record) # บันทึกลงประวัติรวม

            msg = 'Account created successfully!' if lang == 'en' else '✅ สร้างบัญชีสำเร็จ!'
            flash(msg, 'success')
            return redirect(url_for('index'))
    return render_template('create.html')

@app.route('/account/<acc_num>', methods=['GET', 'POST'])
def account_action(acc_num):
    lang = session.get('lang', 'th')
    if acc_num not in accounts:
        msg = 'Account not found!' if lang == 'en' else '⚠️ ไม่พบหมายเลขบัญชีนี้!'
        flash(msg, 'danger')
        return redirect(url_for('index'))
    
    acc = accounts[acc_num]

    if request.method == 'POST':
        action = request.form.get('action')
        amount = float(request.form.get('amount', 0))
        now_time = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        if action == 'deposit':
            if amount > 0:
                acc['balance'] += amount
                record = {'time': now_time, 'account': acc_num, 'username': acc['username'], 'type': 'deposit', 'amount': amount}
                acc['history'].insert(0, record)
                global_history.insert(0, record) # บันทึกลงประวัติรวม
                msg = f'Deposited {amount:,.2f} THB successfully!' if lang == 'en' else f'✅ ฝากเงิน {amount:,.2f} บาท สำเร็จ!'
                flash(msg, 'success')
            else:
                msg = 'Deposit amount must be greater than 0.' if lang == 'en' else '⚠️ จำนวนเงินที่ฝากต้องมากกว่า 0'
                flash(msg, 'danger')
                
        elif action == 'withdraw':
            if amount > 0 and amount <= acc['balance']:
                acc['balance'] -= amount
                record = {'time': now_time, 'account': acc_num, 'username': acc['username'], 'type': 'withdraw', 'amount': amount}
                acc['history'].insert(0, record)
                global_history.insert(0, record) # บันทึกลงประวัติรวม
                msg = f'Withdrew {amount:,.2f} THB successfully!' if lang == 'en' else f'✅ ถอนเงิน {amount:,.2f} บาท สำเร็จ!'
                flash(msg, 'success')
            else:
                msg = 'Insufficient balance or invalid amount.' if lang == 'en' else '⚠️ ยอดเงินในบัญชีไม่เพียงพอ หรือใส่จำนวนเงินไม่ถูกต้อง'
                flash(msg, 'danger')
                
        return redirect(url_for('account_action', acc_num=acc_num))

    return render_template('action.html', account=acc)

@app.route('/delete/<acc_num>')
def delete_account(acc_num):
    lang = session.get('lang', 'th')
    if acc_num in accounts:
        del accounts[acc_num]
        msg = 'Account deleted successfully!' if lang == 'en' else '🗑️ ลบบัญชีผู้ใช้สำเร็จ!'
        flash(msg, 'success')
    return redirect(url_for('index'))

# --- สร้าง Route ใหม่สำหรับหน้าสถิติ ---
@app.route('/stats')
def stats():
    total_system_balance = sum(acc['balance'] for acc in accounts.values())
    total_deposit = sum(r['amount'] for r in global_history if r['type'] == 'deposit')
    total_withdraw = sum(r['amount'] for r in global_history if r['type'] == 'withdraw')
    
    return render_template('stats.html', 
                           history=global_history, 
                           total_system_balance=total_system_balance,
                           total_deposit=total_deposit,
                           total_withdraw=total_withdraw)

if __name__ == '__main__':
    app.run(debug=True)