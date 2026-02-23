import { Injectable } from "@angular/core";
import { HttpInterceptor, HttpRequest, HttpHandler, HttpEvent, HttpErrorResponse } from "@angular/common/http";
import { Observable, throwError, catchError, switchMap } from "rxjs";
import { AuthService } from "./auth.service";

@Injectable()
export class AuthInterceptor implements HttpInterceptor {
    private isRefreshing = false;

    constructor(private authService: AuthService) {}

    intercept(req: HttpRequest<any>, next: HttpHandler): Observable<HttpEvent<any>> {
        
        const token = this.authService.getToken();

        // variable para clonar el token y no modificar ninguna informacion del token original
        const authReq = token 
        ? req.clone({ setHeaders: { Authorization: `Bearer ${token}` }
        }) : req;

        return next.handle(authReq).pipe(
            catchError(error => {
                if (error instanceof HttpErrorResponse && error.status === 401 ) {
                    
                    // comprobacion que no se ha enviado ya una peticion a las rutas y no se generen respuestas innecesarias
                    if(req.url.includes('/auth/refresh') || req.url.includes('/auth/login')) {
                        return throwError(() => error);
                    }
                    // comprobacion que no se esta refrescando la pagina
                    if(this.isRefreshing){
                        return throwError(() => error);
                    }

                    this.isRefreshing = true;

                    // En caso que no salga del flujo generamos un nuevo token, ya que al refrescar la pagina borramos el token almacenado en memoria
                    return this.authService.refreshToken().pipe(
                        switchMap(() => {
                            
                            this.isRefreshing = false;
                            const newToken = this.authService.getToken();
                            
                            if (!newToken) return throwError(() => error);
                            
                            const retryReq = req.clone({ 
                                setHeaders: { Authorization: `Bearer ${newToken}` }
                            });
                            return next.handle(retryReq);
                        }),
                        catchError((err) => {
                            // en caso de no tener un token almacenado en la BBDD lanzamos un error 
                            this.isRefreshing = false;
                            return throwError(() => err);
                        })
                    );
                }
                return throwError(() => error);
            })
        );
    }
}