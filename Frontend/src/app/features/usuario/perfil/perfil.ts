import { Component } from '@angular/core';
import { Publicaciones } from "../../publicaciones/publicaciones";
import { PerfilLayout } from "../../../layout/perfilLayout/perfilLayout";

@Component({
  selector: 'app-perfil',
  imports: [Publicaciones, PerfilLayout],
  templateUrl: './perfil.html',
  styleUrls: ['./perfil.css', '../../../styles/userStyles.css'],
})
export class Perfil {

}
