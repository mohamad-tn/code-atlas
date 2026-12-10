import { Component } from '@angular/core';
import { HttpClient } from '@angular/common/http';
@Component({ selector: 'app-stock' })
export class StockComponent { constructor(private http: HttpClient) {} }
