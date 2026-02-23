import { Component } from '@angular/core';
import { Publicaciones } from '../features/publicaciones/publicaciones';

@Component({
  selector: 'app-home',
  imports: [ Publicaciones],
  templateUrl: './home.html',
  styleUrl: './home.css',
})
export class Home {

}
