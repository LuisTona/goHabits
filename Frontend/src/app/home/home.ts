import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from "@angular/router";

@Component({
  selector: 'app-home',
  imports: [FormsModule, RouterLink],
  templateUrl: './home.html',
  styleUrls: ['./home.css', '../global/formLanding.css'],
})

export class Home {
  login() {
    console.log('Home component loaded');
  }
}
