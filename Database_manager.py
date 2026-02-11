import sqlite3 as sql
from datetime import datetime as dt




class Database:
    def __init__(self, db="list_of_tasks.db"):
        self.db_file=db
        self.connection=sql.connect(self.db_file)
        
        self._create_tables()



    def _create_tables(self):
        cursor=self.connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                            title TEXT,
                            class TEXT,
                            time TEXT,
                            is_important TEXT
                            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS task_log (
                            streak INTEGER DEFAULT 0,
                            finished_tasks_today  INTEGER DEFAULT 0,
                            finished_tasks_all_time INTEGER DEFAULT 0,
                            unfinished_tasks_all_time INTEGER DEFAULT 0
                            )
        """)
        today=dt.now().strftime("%Y%m%d")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS streak_log (
                            streak_increased INTEGER DEFAULT 0,
                            streak_date TEXT DEFAULT 00000000
                            )
        """)

        cursor.execute("SELECT COUNT(*) FROM task_log")
        if cursor.fetchone()[0]==0:
            cursor.execute("INSERT INTO task_log DEFAULT VALUES")
        cursor.execute("SELECT COUNT(*) FROM streak_log")
        if cursor.fetchone()[0]==0:
            cursor.execute("INSERT INTO streak_log DEFAULT VALUES")

        cursor.execute("SELECT * FROM streak_log")
        streak_log=cursor.fetchone()
        if streak_log[0]==1 and streak_log[1]!=today:
            cursor.execute("UPDATE streak_log SET streak_increased=?, SET streak_date=?", (0,today))
        elif streak_log[1]!=today:
            cursor.execute("UPDATE streak_log SET streak_date=?", (today,))

        
        cursor.close()
        self.connection.commit()





    def get_all_tasks(self):
        cursor=self.connection.cursor()
        cursor.execute("SELECT title, class, time, is_important FROM tasks ORDER BY time ASC")

        tasks=cursor.fetchall()
        cursor.close()
        return tuple(tasks)
    



    def get_current_tasks(self):
        cursor=self.connection.cursor()
        current_time=dt.now().strftime("%Y%m%d%H%M")
        cursor.execute("SELECT title, class, time, is_important FROM tasks WHERE time<=? ORDER BY time ASC", (current_time,))

        tasks=cursor.fetchall()
        cursor.close()
        return tuple(tasks)
    



    def get_todays_tasks(self):
        cursor=self.connection.cursor()
        cursor.execute("SELECT title, class, time, is_important FROM tasks WHERE substr(time,1,8)=? ORDER BY time ASC", 
                            (dt.now().strftime("%Y%m%d"),))
        tasks=cursor.fetchall()
        cursor.close()
        return tuple(tasks)
    




    def get_todays_important_tasks(self):
        cursor=self.connection.cursor()
        cursor.execute("SELECT title, class, time, is_important FROM tasks WHERE substr(time,1,8)=? AND is_important=? ORDER BY time ASC", 
                            (dt.now().strftime("%Y%m%d"),"1"))
        tasks=cursor.fetchall()
        cursor.close()
        return tuple(tasks)

    



    def add_task(self, title, task_class, time, is_important):
        cursor=self.connection.cursor()
        cursor.execute("INSERT INTO tasks (title, class, time, is_important) VALUES (?,?,?,?)", 
                            (title,task_class,time,is_important))
        cursor.close()
        self.connection.commit()
    



    def delete_task(self,title):
        cursor=self.connection.cursor()
        cursor.execute("DELETE FROM tasks WHERE title=?",(title,))
        cursor.close()
        self.connection.commit()



    def delete_all_tasks(self):
        cursor=self.connection.cursor()
        cursor.execute("DELETE FROM tasks")
        cursor.close()
        self.connection.commit()



    def delete_all_log(self):
        cursor=self.connection.cursor()
        cursor.execute("DELETE FROM task_log")
        cursor.execute("DELETE FROM streak_log")
        cursor.close()
        self.connection.commit()



    def get_task_log(self):
        cursor=self.connection.cursor()
        cursor.execute("SELECT * FROM task_log")
        log=cursor.fetchone()
        cursor.close()
        return log
    



    def finish_task(self,title):
        cursor=self.connection.cursor()
        cursor.execute("SELECT title FROM tasks WHERE title=?", (title,))
        if cursor.fetchone():
            self.delete_task(title)
            
            cursor.execute("""
                UPDATE task_log
                               SET finished_tasks_today=finished_tasks_today+1,
                                finished_tasks_all_time=finished_tasks_all_time+1 
            """)
            
    
            remaining_tasks_today=len(self.get_todays_tasks())
            log=self.get_task_log()
            cursor.execute("SELECT * FROM streak_log")
            streak_log=cursor.fetchone()
            
            finished_tasks_today=log[1]
            if streak_log[0]==0 and finished_tasks_today/(remaining_tasks_today+finished_tasks_today) > 0.75:
                cursor.execute("UPDATE task_log SET streak=streak+1")
                cursor.execute("UPDATE streak_log SET streak_increased=1")
        else:
            raise ValueError(f"Task '{title}' was not found in the database")

        cursor.close()
        self.connection.commit()



    def close_database(self):
        self.connection.commit()
        self.connection.close()
        






