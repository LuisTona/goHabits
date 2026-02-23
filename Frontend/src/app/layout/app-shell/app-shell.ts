import { Component, signal } from '@angular/core';
import { RouterModule } from '@angular/router';
import { MenuLateral } from "../menu-lateral/menu-lateral";
@Component({
  selector: 'app-shell',
  standalone: true,
  imports: [RouterModule, MenuLateral],
  templateUrl: './app-shell.html',
  styleUrl: './app-shell.css'
})
export class AppShell {
}
