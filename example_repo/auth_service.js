/**
 * Authentication service for handling user login and session management
 */

const jwt = require('jsonwebtoken');
const bcrypt = require('bcrypt');
const crypto = require('crypto');

class AuthService {
    constructor(secretKey, tokenExpiry = '24h') {
        this.secretKey = secretKey;
        this.tokenExpiry = tokenExpiry;
        this.refreshTokens = new Map();
    }

    /**
     * Hash a password using bcrypt
     * @param {string} password - Plain text password
     * @returns {Promise<string>} - Hashed password
     */
    async hashPassword(password) {
        const saltRounds = 12;
        return await bcrypt.hash(password, saltRounds);
    }

    /**
     * Verify a password against its hash
     * @param {string} password - Plain text password
     * @param {string} hash - Hashed password
     * @returns {Promise<boolean>} - True if password matches
     */
    async verifyPassword(password, hash) {
        return await bcrypt.compare(password, hash);
    }

    /**
     * Generate a JWT token for a user
     * @param {Object} user - User object
     * @returns {string} - JWT token
     */
    generateToken(user) {
        const payload = {
            userId: user.id,
            email: user.email,
            role: user.role || 'user'
        };

        return jwt.sign(payload, this.secretKey, {
            expiresIn: this.tokenExpiry,
            issuer: 'auth-service',
            audience: 'app-users'
        });
    }

    /**
     * Verify and decode a JWT token
     * @param {string} token - JWT token
     * @returns {Object|null} - Decoded payload or null if invalid
     */
    verifyToken(token) {
        try {
            return jwt.verify(token, this.secretKey, {
                issuer: 'auth-service',
                audience: 'app-users'
            });
        } catch (error) {
            console.error('Token verification failed:', error.message);
            return null;
        }
    }

    /**
     * Generate a refresh token
     * @returns {string} - Refresh token
     */
    generateRefreshToken() {
        return crypto.randomBytes(32).toString('hex');
    }

    /**
     * Store a refresh token for a user
     * @param {string} userId - User ID
     * @param {string} refreshToken - Refresh token
     */
    storeRefreshToken(userId, refreshToken) {
        this.refreshTokens.set(refreshToken, {
            userId,
            createdAt: new Date(),
            expiresAt: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000) // 7 days
        });
    }

    /**
     * Validate a refresh token
     * @param {string} refreshToken - Refresh token
     * @returns {Object|null} - Token data or null if invalid
     */
    validateRefreshToken(refreshToken) {
        const tokenData = this.refreshTokens.get(refreshToken);
        
        if (!tokenData) {
            return null;
        }

        if (new Date() > tokenData.expiresAt) {
            this.refreshTokens.delete(refreshToken);
            return null;
        }

        return tokenData;
    }

    /**
     * Revoke a refresh token
     * @param {string} refreshToken - Refresh token to revoke
     */
    revokeRefreshToken(refreshToken) {
        this.refreshTokens.delete(refreshToken);
    }

    /**
     * Authenticate user with email and password
     * @param {string} email - User email
     * @param {string} password - User password
     * @param {Function} getUserByEmail - Function to get user from database
     * @returns {Promise<Object|null>} - User object or null if authentication fails
     */
    async authenticateUser(email, password, getUserByEmail) {
        try {
            const user = await getUserByEmail(email);
            if (!user) {
                return null;
            }

            const isValidPassword = await this.verifyPassword(password, user.passwordHash);
            if (!isValidPassword) {
                return null;
            }

            return {
                id: user.id,
                email: user.email,
                role: user.role,
                isActive: user.isActive
            };
        } catch (error) {
            console.error('Authentication error:', error);
            return null;
        }
    }

    /**
     * Create a new user session
     * @param {Object} user - User object
     * @returns {Object} - Session data with tokens
     */
    createSession(user) {
        const accessToken = this.generateToken(user);
        const refreshToken = this.generateRefreshToken();
        
        this.storeRefreshToken(user.id, refreshToken);

        return {
            accessToken,
            refreshToken,
            expiresIn: this.tokenExpiry,
            user: {
                id: user.id,
                email: user.email,
                role: user.role
            }
        };
    }
}

module.exports = AuthService;

