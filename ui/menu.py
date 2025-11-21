"""
Menu UI for Texas Poker Game
"""
import pygame

class Menu:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont(None, 48)
        self.small_font = pygame.font.SysFont(None, 36)
        self.button_font = pygame.font.SysFont(None, 32)
        self.selected_option = 0
        self.options = ["Offline Mode", "Online Mode", "Settings", "Quit"]
        self.running = True
        self.offline_mode = True
        self.num_players = 4  # Default number of players for offline mode
        
        # Colors
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        self.BLUE = (0, 100, 255)
        self.LIGHT_BLUE = (173, 216, 230)
        self.GRAY = (128, 128, 128)
        self.DARK_GRAY = (64, 64, 64)
        
        # Initialize online mode variables
        self.setup_online_mode()
        
    def draw(self):
        """Draw the main menu"""
        # Fill the screen with a background color
        self.screen.fill(self.DARK_GRAY)
        
        # Draw title
        title = self.font.render("Texas Poker", True, self.WHITE)
        title_rect = title.get_rect(center=(self.screen.get_width()//2, 100))
        self.screen.blit(title, title_rect)
        
        # Draw menu options
        button_width = 300
        button_height = 60
        spacing = 20
        start_y = 200
        
        for i, option in enumerate(self.options):
            button_color = self.LIGHT_BLUE if i == self.selected_option else self.BLUE
            button_rect = pygame.Rect(
                (self.screen.get_width() - button_width) // 2,
                start_y + i * (button_height + spacing),
                button_width,
                button_height
            )
            
            pygame.draw.rect(self.screen, button_color, button_rect)
            pygame.draw.rect(self.screen, self.WHITE, button_rect, 2)  # Border
            
            text = self.button_font.render(option, True, self.WHITE)
            text_rect = text.get_rect(center=button_rect.center)
            self.screen.blit(text, text_rect)
            
        # If in offline mode, also show number of players selection
        if self.offline_mode and self.selected_option == 0:
            self.draw_player_selection(start_y + len(self.options) * (button_height + spacing))
        elif not self.offline_mode and self.selected_option == 1:
            # Show online mode options
            self.draw_online_options(start_y + len(self.options) * (button_height + spacing))
            
    def draw_player_selection(self, y):
        """Draw UI for selecting number of players"""
        # Draw label
        label = self.small_font.render("Number of Players:", True, self.WHITE)
        label_rect = label.get_rect(center=(self.screen.get_width()//2, y + 40))
        self.screen.blit(label, label_rect)
        
        # Draw number selection
        num_width = 50
        num_height = 50
        num_spacing = 10
        start_x = (self.screen.get_width() - (7 * (num_width + num_spacing))) // 2
        
        for i in range(2, 9):  # Players 2-8
            num_rect = pygame.Rect(start_x + (i-2) * (num_width + num_spacing), y + 80, num_width, num_height)
            color = self.LIGHT_BLUE if i == self.num_players else self.BLUE
            pygame.draw.rect(self.screen, color, num_rect)
            pygame.draw.rect(self.screen, self.WHITE, num_rect, 2)
            
            num_text = self.button_font.render(str(i), True, self.WHITE)
            num_text_rect = num_text.get_rect(center=num_rect.center)
            self.screen.blit(num_text, num_text_rect)
            
    def draw_online_options(self, y):
        """Draw UI for online mode options"""
        # Draw host or join options
        option_width = 250
        option_height = 50
        option_spacing = 15
        start_x = (self.screen.get_width() - option_width) // 2
        
        online_options = ["Host Game", "Join Game"]
        for i, option in enumerate(online_options):
            option_rect = pygame.Rect(
                start_x,
                y + i * (option_height + option_spacing),
                option_width,
                option_height
            )
            
            color = self.LIGHT_BLUE if i == self.selected_online_option else self.BLUE
            pygame.draw.rect(self.screen, color, option_rect)
            pygame.draw.rect(self.screen, self.WHITE, option_rect, 2)
            
            text = self.button_font.render(option, True, self.WHITE)
            text_rect = text.get_rect(center=option_rect.center)
            self.screen.blit(text, text_rect)
        
        # If joining game, show input for IP address
        if hasattr(self, 'selected_online_option') and self.selected_online_option == 1:  # Join Game
            ip_label = self.small_font.render("Enter Host IP:", True, self.WHITE)
            self.screen.blit(ip_label, (start_x, y + 2 * (option_height + option_spacing)))
            
            # Draw IP input box
            ip_input_rect = pygame.Rect(start_x, y + 2 * (option_height + option_spacing) + 30, 200, 40)
            pygame.draw.rect(self.screen, self.WHITE, ip_input_rect, 2)
            
            ip_text = self.small_font.render(self.host_ip, True, self.WHITE)
            self.screen.blit(ip_text, (start_x + 5, y + 2 * (option_height + option_spacing) + 35))
    
    def setup_online_mode(self):
        """Initialize variables for online mode"""
        self.selected_online_option = 0
        self.host_ip = "127.0.0.1"  # Default to localhost
        self.host_ip_input_active = False
            
    def handle_input(self, event):
        """Handle input events for the menu"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_option = (self.selected_option - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_option = (self.selected_option + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                if self.selected_option == 0:  # Offline Mode
                    self.offline_mode = True
                    return "offline", self.num_players
                elif self.selected_option == 1:  # Online Mode
                    # If in online mode, handle sub-options
                    if not self.offline_mode:
                        if self.selected_online_option == 0:  # Host Game
                            return "host_game", self.host_ip
                        else:  # Join Game
                            return "join_game", self.host_ip
                    else:
                        # If we haven't set up online mode yet
                        self.offline_mode = False
                        return "online_select", None
                elif self.selected_option == 2:  # Settings
                    return "settings", None
                elif self.selected_option == 3:  # Quit
                    return "quit", None
            elif event.key == pygame.K_RIGHT and self.selected_option == 0 and self.offline_mode:
                # Increase number of players
                if self.num_players < 8:
                    self.num_players += 1
            elif event.key == pygame.K_LEFT and self.selected_option == 0 and self.offline_mode:
                # Decrease number of players
                if self.num_players > 2:
                    self.num_players -= 1
            elif not self.offline_mode and self.selected_option == 1:
                # Handle online mode navigation
                if event.key == pygame.K_UP:
                    self.selected_online_option = (self.selected_online_option - 1) % 2
                elif event.key == pygame.K_DOWN:
                    self.selected_online_option = (self.selected_online_option + 1) % 2
                elif event.key == pygame.K_BACKSPACE and self.selected_online_option == 1:
                    if len(self.host_ip) > 0:
                        self.host_ip = self.host_ip[:-1]
                elif event.key != pygame.K_RETURN and event.key != pygame.K_UP and event.key != pygame.K_DOWN:
                    # Add character to IP input if on Join Game option
                    if self.selected_online_option == 1:
                        # Only allow valid IP characters
                        if event.unicode in '0123456789.':
                            if len(self.host_ip) < 15:  # Limit IP length
                                self.host_ip += event.unicode
        elif event.type == pygame.MOUSEBUTTONDOWN:
            # Check if clicked on menu buttons
            button_width = 300
            button_height = 60
            spacing = 20
            start_y = 200
            
            for i, option in enumerate(self.options):
                button_rect = pygame.Rect(
                    (self.screen.get_width() - button_width) // 2,
                    start_y + i * (button_height + spacing),
                    button_width,
                    button_height
                )
                
                if button_rect.collidepoint(event.pos):
                    self.selected_option = i
                    if i == 0:  # Offline Mode
                        self.offline_mode = True
                        return "offline", self.num_players
                    elif i == 1:  # Online Mode
                        if not self.offline_mode:
                            if self.selected_online_option == 0:  # Host Game
                                return "host_game", self.host_ip
                            else:  # Join Game
                                return "join_game", self.host_ip
                        else:
                            self.offline_mode = False
                            return "online_select", None
                    elif i == 2:  # Settings
                        return "settings", None
                    elif i == 3:  # Quit
                        return "quit", None
            
            # Check if clicked on player number buttons (offline mode)
            if self.selected_option == 0 and self.offline_mode:
                num_width = 50
                num_height = 50
                num_spacing = 10
                start_x = (self.screen.get_width() - (7 * (num_width + num_spacing))) // 2
                
                for i in range(2, 9):
                    num_rect = pygame.Rect(start_x + (i-2) * (num_width + num_spacing), start_y + len(self.options) * (button_height + spacing) + 80, num_width, num_height)
                    if num_rect.collidepoint(event.pos):
                        self.num_players = i
                        return "offline", self.num_players
            
            # Check if clicked on online mode sub-options
            if self.selected_option == 1 and not self.offline_mode:
                option_width = 250
                option_height = 50
                option_spacing = 15
                start_x = (self.screen.get_width() - option_width) // 2
                online_start_y = start_y + len(self.options) * (button_height + spacing)
                
                for i in range(2):  # Host and Join options
                    option_rect = pygame.Rect(
                        start_x,
                        online_start_y + i * (option_height + option_spacing),
                        option_width,
                        option_height
                    )
                    
                    if option_rect.collidepoint(event.pos):
                        self.selected_online_option = i

                # Check if clicked on IP input box (when joining game)
                if self.selected_online_option == 1:  # Join Game
                    ip_input_rect = pygame.Rect(start_x, online_start_y + 2 * (option_height + option_spacing) + 30, 200, 40)
                    if ip_input_rect.collidepoint(event.pos):
                        self.host_ip_input_active = True
        
        return None, None