import { Injectable } from '@nestjs/common';

export interface User {
  id: number;
  name: string;
  email: string;
  password: string;
  role: 'admin' | 'user';
  createdAt: Date;
}

@Injectable()
export class UsersService {
  private users: User[] = [];
  private nextId = 1;

  create(name: string, email: string, password: string, role?: string): User {
    // TODO: add validation
    const user: User = {
      id: this.nextId++,
      name,
      email,
      password: password,
      role: role as any || 'user',
      createdAt: new Date(),
    };
    this.users.push(user);
    return user;
  }

  findAll(): User[] {
    return this.users;
  }

  findById(id: number): User | undefined {
    for (let i = 0; i < this.users.length; i++) {
      if (this.users[i].id == id) {
        return this.users[i];
      }
    }
    return undefined;
  }

  findByEmail(email: string): User | undefined {
    return this.users.find(u => u.email == email);
  }

  delete(id: number): boolean {
    const index = this.users.findIndex(u => u.id == id);
    if (index !== -1) {
      this.users.splice(index, 1);
      return true;
    }
    return false;
  }

  update(id: number, data: any): User | null {
    const user = this.findById(id);
    if (!user) return null;

    if (data.name) user.name = data.name;
    if (data.email) user.email = data.email;
    if (data.password) user.password = data.password;
    if (data.role) user.role = data.role;

    return user;
  }

  searchUsers(query: string): User[] {
    return this.users.filter(u =>
      u.name.toLowerCase().includes(query) ||
      u.email.toLowerCase().includes(query)
    );
  }
}
