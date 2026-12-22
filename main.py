import pygame
import json
from datetime import datetime

class Button:
    def __init__(self, x, y, w, h, text=None, category=None, dueDate=None, priority=0):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = pygame.font.Font(None, 20)
        self.category = category
        self.dueDate = dueDate
        self.priority = priority

    def draw(self, screen, color="#222533", scrollOffset=0):
        rect = self.rect.move(0, -scrollOffset)
        pygame.draw.rect(screen, color, rect)

        color = "#EFBF04" if self.priority else "#E5E7EB"

        text_surface = self.font.render(self.text, True, color)
        text_rect = text_surface.get_rect(center=rect.center)
        screen.blit(text_surface, text_rect)

        dueDate_surface = self.font.render(self.dueDate, True, "#E5E7EB")
        dueDate_rect = dueDate_surface.get_rect(bottomleft=(rect.left + 10, rect.bottom - 10))
        dueDate_surface.set_alpha(128)
        screen.blit(dueDate_surface, dueDate_rect)

        category_surface = self.font.render(self.category, True, "#E5E7EB")
        category_rect = category_surface.get_rect(bottomleft=(rect.left + 10, rect.top + 20))
        category_surface.set_alpha(64)
        screen.blit(category_surface, category_rect)

    def __str__(self):
        return f"Button x: {self.x}, y: {self.y}, w: {self.w}, h: {self.h}, text: {self.text}, category: {self.category}, dueDate: {self.dueDate}, priority: {self.priority}"


pygame.init()
pygame.display.set_caption('Tasks')

scrollOffset = 0
scrollSpeed = 30

tab = "viewTasks"

def load():
    """
    Loads and returns the json content of tasks.json
    """
    with open('tasks.json', 'r') as f:
        data = json.load(f)

    return data

try:
    data = load()

except FileNotFoundError:
    with open('tasks.json', 'w') as f:
        f.write("[\n]")
    data = load()

def hover(button, scrollOffset=0):
    """
    Changes rectangle color upon hovering
    """
    rect = button.rect.move(0, -scrollOffset)

    color = "#8B7CF6" if rect.collidepoint(pygame.mouse.get_pos()) else "#222533"
    button.draw(screen, color, scrollOffset)

offsetx = 90
offsety = 10
historyOffsety = 10
viewTaskButtons = {}
historyButtons = {}

for task in data:
    if task['category'] != "":
        category = f"#{task['category']}"
    else:
        category = task['category']

    if task['dueDate'] != "":
        due_date = datetime.strptime(task['dueDate'], "%Y/%m/%d").date()
        if due_date > datetime.now().date() and not task['completed']:
            viewTaskButtons[task["id"]] = Button(offsetx, offsety, 620, 75, task["name"], category, task["dueDate"], task["priority"])
            offsety += 75 + 5
    else:
        if not task['completed']:
            viewTaskButtons[task["id"]] = Button(offsetx, offsety, 620, 75, task["name"], category, task["dueDate"], task["priority"])
            offsety += 75 + 5
    
    historyButtons[task["id"]] = Button(offsetx, historyOffsety, 620, 75, task["name"], category, task["dueDate"], task["priority"])
    historyOffsety += 75 + 5

screen = pygame.display.set_mode((720, 400))
clock = pygame.time.Clock()

addTaskButton = Button(10, 10, 75, 75, "Add task")
viewTasksButton = Button(10, 90, 75, 75, "View tasks")
viewHistoryButton = Button(10, 170, 75, 75, "History")
switchTabButtons = [
    addTaskButton, 
    viewTasksButton, 
    viewHistoryButton
]

running = True
while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if addTaskButton.rect.collidepoint(event.pos):
                    tab = "addTask"
                    scrollOffset = 0

                elif viewTasksButton.rect.collidepoint(event.pos):
                    tab = "viewTasks"
                    scrollOffset = 0

                elif viewHistoryButton.rect.collidepoint(event.pos):
                    tab = "history"
                    scrollOffset = 0

        if event.type == pygame.MOUSEWHEEL:
            if pygame.Rect(90, 0, 630, 400).collidepoint(pygame.mouse.get_pos()):
                scrollOffset -= event.y * scrollSpeed

    if tab == "viewTasks":
        maxScroll = max(0, len(viewTaskButtons) * 80 - 400)

    elif tab == "history":
        maxScroll = max(0, len(historyButtons) * 80 - 400)

    else:
        maxScroll = 0

    scrollOffset = max(0, min(scrollOffset, maxScroll))

    screen.fill("#171923")
    clock.tick(30)

    for button in switchTabButtons:
        hover(button)

    clip_rect = pygame.Rect(90, 0, 630, 400)
    screen.set_clip(clip_rect)

    if tab == "addTask":
        ...

    elif tab == "viewTasks":
        for button in viewTaskButtons.values():
            hover(button, scrollOffset)

    elif tab == "history":
        for button in historyButtons.values():
            hover(button, scrollOffset)


    screen.set_clip(None)
    pygame.display.flip()

pygame.quit()