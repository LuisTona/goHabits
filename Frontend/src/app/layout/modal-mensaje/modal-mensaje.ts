import {Component, EventEmitter, Output, Input} from '@angular/core';

@Component({
  selector: 'app-modal-mensaje',
  templateUrl: './modal-mensaje.html',
  styleUrls: ['./modal-mensaje.css'],
  imports: []
})
export class ModalMensaje {
    @Output() cerrar = new EventEmitter<void>();
    @Input() mensaje: string = '';
    @Input() accion: string = '';
    
    cerrarModal() {
        window.location.reload()
        this.cerrar.emit();
    }
}