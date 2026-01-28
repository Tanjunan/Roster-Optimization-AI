import pulp
from datetime import datetime, timedelta

class RosterOptimizer:
    def __init__(self, staff_data, start_date):
        self.staff = staff_data
        self.start_date = start_date
        self.workers = list(staff_data.keys())
        self.prob = pulp.LpProblem("Roster_Optimization", pulp.LpMinimize)
        
        # Variables
        self.x = pulp.LpVariable.dicts("x", (self.workers, range(7), range(10, 21)), cat='Binary')
        self.is_working = pulp.LpVariable.dicts("is_working", (self.workers, range(7)), cat='Binary')

    def add_constraints(self):
        for d in range(7):
            current_date = self.start_date + timedelta(days=d)
            # Aestheticswear Hours: Late nights Thu/Fri (21:00), others 19:00
            close_h = 21 if current_date.weekday() in [3, 4] else 19
            hours = list(range(10, close_h))

            # 1. Coverage Logic
            for h in hours:
                # Management Presence: You (ASM) work Tue-Sat 10-18
                asm_on = (1 <= current_date.weekday() <= 5 and 10 <= h < 18)
                target_total = 3
                mgt_count = 1 + (1 if asm_on else 0) # Richard + You
                self.prob += pulp.lpSum(self.x[w][d][h] for w in self.workers) >= max(1, target_total - mgt_count)

            # 2. Shift Rules
            for w in self.workers:
                daily_h = pulp.lpSum(self.x[w][d][h] for h in hours)
                self.prob += daily_h >= self.is_working[w][d] * 5
                self.prob += daily_h <= self.is_working[w][d] * 9

                # Continuity (No Gaps)
                for i, h_start in enumerate(hours[:-2]):
                    for j, h_end in enumerate(hours[i+2:], i+2):
                        for h_mid in hours[i+1:j]:
                            self.prob += self.x[w][d][h_start] + self.x[w][d][h_end] - self.x[w][d][h_mid] <= 1

    def set_objective(self):
        obj_terms = []
        for d in range(7):
            is_wknd = (self.start_date + timedelta(days=d)).weekday() >= 5
            for w in self.workers:
                rate = self.staff[w]['rate'] * (1.25 if is_wknd else 1)
                # Preference: Kate Weekdays, Nathan Weekends
                weight = -60 if (w == 'Kate' and not is_wknd) or (w == 'Nathan' and is_wknd) else 0
                for h in range(10, 21):
                    obj_terms.append(self.x[w][d][h] * (rate + weight))
        self.prob += pulp.lpSum(obj_terms)

    def solve_and_print(self):
        self.prob.solve(pulp.PULP_CBC_CMD(msg=0))
        
        if pulp.LpStatus[self.prob.status] != 'Optimal':
            print("No optimal solution found!")
            return

        total_cost = 0
        print(f"\nOPTIMIZED ROSTER FOR WEEK STARTING: {self.start_date.strftime('%Y-%m-%d')}")
        print("="*60)

        for d in range(7):
            current_date = self.start_date + timedelta(days=d)
            print(f"\n[{current_date.strftime('%A').upper()}]")
            
            close_h = 21 if current_date.weekday() in [3, 4] else 19
            for h in range(10, close_h):
                active = [w for w in self.workers if pulp.value(self.x[w][d][h]) == 1]
                
                # Logic for Management display
                mgt = ["RICHARD"]
                if (1 <= current_date.weekday() <= 5 and 10 <= h < 18):
                    mgt.append("YOU (ASM)")
                
                print(f"{h:02d}:00 | {', '.join(active)} [+ {' & '.join(mgt)}]")
                
                # Cost Calculation
                is_wknd = current_date.weekday() >= 5
                for w in active:
                    total_cost += self.staff[w]['rate'] * (1.25 if is_wknd else 1)

        print("\n" + "="*60)
        print(f"TOTAL ESTIMATED CASUAL BUDGET: ${total_cost:.2f}")
        print("="*60)

# RUNNING THE CODE
if __name__ == "__main__":
    # 1. Define Staff
    staff_config = {
        'Kate': {'rate': 33.19},
        'Nathan': {'rate': 33.19},
        'Suzie': {'rate': 24.00},
        'Cassius': {'rate': 24.00}
    }

    # 2. Initialize
    # Let's set it to next Monday so it looks relevant for your interview!
    optimizer = RosterOptimizer(staff_config, datetime(2026, 2, 2))
    
    # 3. Execute
    optimizer.add_constraints()
    optimizer.set_objective()
    optimizer.solve_and_print()